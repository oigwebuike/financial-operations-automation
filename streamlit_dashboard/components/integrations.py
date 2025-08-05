# Streamlit Dashboard - Integration Components
# Split from main app.py for better organization

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from collections import defaultdict
import pandas as pd
import numpy as np

import stripe
import requests

logger = logging.getLogger(__name__)

class StripeIntegration:
    """Stripe API integration for payment data"""
    
    def __init__(self, api_key: str):
        if api_key and api_key not in ["demo_mode", "your_stripe_secret_key", ""]:
            # Validate key format
            if api_key.startswith(('sk_', 'rk_')):  # Accept both secret and restricted keys
                stripe.api_key = api_key
                self.client = stripe
                self.enabled = True
                self.key_type = "restricted" if api_key.startswith('rk_') else "secret"
                
                # Component-level logging (no UI feedback here)
                logger.info(f"Stripe {self.key_type} key configured in integrations component")
            else:
                logger.error("Invalid Stripe API key format")
                self.enabled = False
        else:
            self.enabled = False
            self.key_type = "demo"
    
    def get_payment_intents(self, days: int = 30) -> List[Dict]:
        """Fetch payment intents from last N days"""
        if not self.enabled:
            return self._generate_mock_payments(days)
            
        try:
            since = int((datetime.now() - timedelta(days=days)).timestamp())
            intents = self.client.PaymentIntent.list(
                created={'gte': since},
                limit=100
            )
            return [self._format_payment_intent(intent) for intent in intents.data]
        except Exception as e:
            logger.error(f"Stripe API error: {e}")
            return self._generate_mock_payments(days)
    
    def _format_payment_intent(self, intent) -> Dict:
        """Format payment intent for dashboard"""
        return {
            'id': intent.id,
            'amount': intent.amount / 100,
            'currency': intent.currency,
            'status': intent.status,
            'created': datetime.fromtimestamp(intent.created),
            'customer_id': intent.customer,
            'description': intent.description or '',
            'payment_method': intent.charges.data[0].payment_method_details.type if intent.charges.data else 'unknown'
        }
    
    def get_failed_payments(self) -> List[Dict]:
        """Get failed payments requiring attention"""
        if not self.enabled:
            return self._generate_mock_failed_payments()
            
        try:
            failed_intents = self.client.PaymentIntent.list(
                status='requires_payment_method',
                limit=50
            )
            return [self._format_payment_intent(intent) for intent in failed_intents.data]
        except Exception as e:
            logger.error(f"Failed to fetch failed payments: {e}")
            return self._generate_mock_failed_payments()
    
    def _generate_mock_payments(self, days: int) -> List[Dict]:
        """Generate mock payment data for demo"""
        payments = []
        for i in range(np.random.randint(20, 50)):
            payments.append({
                'id': f'pi_mock_{i}',
                'amount': np.random.uniform(10, 500),
                'currency': 'usd',
                'status': np.random.choice(['succeeded', 'failed', 'pending'], p=[0.85, 0.10, 0.05]),
                'created': datetime.now() - timedelta(days=np.random.randint(0, days)),
                'customer_id': f'cus_mock_{np.random.randint(1, 20)}',
                'description': f'Subscription payment {i}',
                'payment_method': np.random.choice(['card', 'bank_account', 'paypal'])
            })
        return payments
    
    def _generate_mock_failed_payments(self) -> List[Dict]:
        """Generate mock failed payment data"""
        failed = []
        for i in range(np.random.randint(5, 15)):
            failed.append({
                'id': f'pi_failed_{i}',
                'amount': np.random.uniform(20, 200),
                'currency': 'usd',
                'status': 'requires_payment_method',
                'created': datetime.now() - timedelta(days=np.random.randint(0, 7)),
                'customer_id': f'cus_failed_{i}',
                'description': f'Failed subscription payment {i}',
                'payment_method': 'card'
            })
        return failed
    
    def test_key_permissions(self) -> Dict[str, bool]:
        """Test what permissions the current key has"""
        if not self.enabled:
            return {}
        
        permissions = {}
        test_cases = [
            ("payment_intents", lambda: stripe.PaymentIntent.list(limit=1)),
            ("customers", lambda: stripe.Customer.list(limit=1)),
            ("charges", lambda: stripe.Charge.list(limit=1)),
            ("balance", lambda: stripe.Balance.retrieve()),
        ]
        
        for name, test_func in test_cases:
            try:
                test_func()
                permissions[name] = True
            except stripe.error.PermissionError:
                permissions[name] = False
            except Exception:
                permissions[name] = False
        
        return permissions

class ChargebeeIntegration:
    """Chargebee API integration for subscription data"""
    
    def __init__(self, api_key: str, site_name: str):
        if api_key and api_key != "your_chargebee_api_key":
            self.api_key = api_key
            self.site_name = site_name
            self.base_url = f"https://{site_name}.chargebee.com/api/v2"
            self.headers = {
                'Authorization': f'Basic {api_key}',
                'Content-Type': 'application/json'
            }
            self.enabled = True
        else:
            self.enabled = False
    
    def get_subscriptions(self, status: str = None) -> List[Dict]:
        """Fetch subscriptions with optional status filter"""
        if not self.enabled:
            return self._generate_mock_subscriptions(status)
            
        try:
            url = f"{self.base_url}/subscriptions"
            params = {'limit': 100}
            if status:
                params['status[is]'] = status
                
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            return [self._format_subscription(sub['subscription']) for sub in data['list']]
        except Exception as e:
            logger.error(f"Chargebee API error: {e}")
            return self._generate_mock_subscriptions(status)
    
    def _format_subscription(self, sub: Dict) -> Dict:
        """Format subscription for dashboard"""
        return {
            'id': sub['id'],
            'customer_id': sub['customer_id'],
            'plan_id': sub['plan_id'],
            'status': sub['status'],
            'mrr': sub.get('mrr', 0) / 100,
            'created_at': datetime.fromtimestamp(sub['created_at']),
            'trial_end': datetime.fromtimestamp(sub['trial_end']) if sub.get('trial_end') else None,
            'next_billing_at': datetime.fromtimestamp(sub['next_billing_at']) if sub.get('next_billing_at') else None
        }
    
    def get_invoices(self, status: str = None) -> List[Dict]:
        """Fetch invoices with optional status filter"""
        if not self.enabled:
            return self._generate_mock_invoices(status)
            
        try:
            url = f"{self.base_url}/invoices"
            params = {'limit': 100}
            if status:
                params['status[is]'] = status
                
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            return [self._format_invoice(inv['invoice']) for inv in data['list']]
        except Exception as e:
            logger.error(f"Chargebee invoice API error: {e}")
            return self._generate_mock_invoices(status)
    
    def _format_invoice(self, invoice: Dict) -> Dict:
        """Format invoice for dashboard"""
        return {
            'id': invoice['id'],
            'customer_id': invoice['customer_id'],
            'subscription_id': invoice.get('subscription_id'),
            'status': invoice['status'],
            'amount': invoice['total'] / 100,
            'due_date': datetime.fromtimestamp(invoice['due_date']) if invoice.get('due_date') else None,
            'paid_at': datetime.fromtimestamp(invoice['paid_at']) if invoice.get('paid_at') else None
        }
    
    def _generate_mock_subscriptions(self, status: str = None) -> List[Dict]:
        """Generate mock subscription data"""
        statuses = ['active', 'cancelled', 'trial', 'paused'] if not status else [status]
        subscriptions = []
        
        for i in range(np.random.randint(50, 100)):
            sub_status = np.random.choice(statuses)
            subscriptions.append({
                'id': f'sub_mock_{i}',
                'customer_id': f'cus_mock_{i}',
                'plan_id': f'plan_{np.random.choice(["basic", "pro", "enterprise"])}',
                'status': sub_status,
                'mrr': np.random.uniform(10, 500),
                'created_at': datetime.now() - timedelta(days=np.random.randint(30, 365)),
                'trial_end': datetime.now() + timedelta(days=np.random.randint(1, 14)) if sub_status == 'trial' else None,
                'next_billing_at': datetime.now() + timedelta(days=30)
            })
        return subscriptions
    
    def _generate_mock_invoices(self, status: str = None) -> List[Dict]:
        """Generate mock invoice data"""
        statuses = ['paid', 'payment_due', 'void'] if not status else [status]
        invoices = []
        
        for i in range(np.random.randint(30, 80)):
            inv_status = np.random.choice(statuses)
            invoices.append({
                'id': f'inv_mock_{i}',
                'customer_id': f'cus_mock_{i}',
                'subscription_id': f'sub_mock_{i}',
                'status': inv_status,
                'amount': np.random.uniform(20, 300),
                'due_date': datetime.now() + timedelta(days=np.random.randint(1, 30)),
                'paid_at': datetime.now() - timedelta(days=np.random.randint(1, 10)) if inv_status == 'paid' else None
            })
        return invoices
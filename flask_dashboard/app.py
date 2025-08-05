# Flask Financial Operations Dashboard
# This is the reorganized Flask application from the original code

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from collections import defaultdict
import pandas as pd
import numpy as np
import os

# Third-party imports
import stripe
import requests
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import plotly.graph_objs as go
import plotly.utils

# Import from config
from config import Config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class BillingMetrics:
    """Core billing metrics structure"""
    mrr: float
    arr: float
    churn_rate: float
    ltv: float
    cac: float
    revenue_growth: float
    failed_payments: int
    pending_invoices: int
    disputed_charges: int
    reconciliation_discrepancies: int

@dataclass
class Alert:
    """Alert structure for monitoring"""
    id: str
    severity: str  # critical, warning, info
    message: str
    timestamp: datetime
    source: str  # stripe, chargebee, workflow
    resolved: bool = False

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
                
                # Flask-specific logging (no Streamlit UI)
                logger.info(f"Stripe {self.key_type} key configured successfully")
                if self.key_type == "secret":
                    logger.warning("Consider using a restricted key for better security")
            else:
                logger.error("Invalid Stripe API key format")
                self.enabled = False
        else:
            self.enabled = False
            self.key_type = "demo"
            logger.info("Running in Stripe demo mode")
    
    
    async def get_payment_intents(self, days: int = 30) -> List[Dict]:
        """Fetch payment intents from last N days"""
        try:
            since = int((datetime.now() - timedelta(days=days)).timestamp())
            intents = self.client.PaymentIntent.list(
                created={'gte': since},
                limit=100
            )
            return [self._format_payment_intent(intent) for intent in intents.data]
        except Exception as e:
            logger.error(f"Stripe API error: {e}")
            return []
    
    def _format_payment_intent(self, intent) -> Dict:
        """Format payment intent for dashboard"""
        return {
            'id': intent.id,
            'amount': intent.amount / 100,  # Convert cents to dollars
            'currency': intent.currency,
            'status': intent.status,
            'created': datetime.fromtimestamp(intent.created),
            'customer_id': intent.customer,
            'description': intent.description or '',
            'payment_method': intent.charges.data[0].payment_method_details.type if intent.charges.data else 'unknown'
        }
    
    async def get_failed_payments(self) -> List[Dict]:
        """Get failed payments requiring attention"""
        try:
            failed_intents = self.client.PaymentIntent.list(
                status='requires_payment_method',
                limit=50
            )
            return [self._format_payment_intent(intent) for intent in failed_intents.data]
        except Exception as e:
            logger.error(f"Failed to fetch failed payments: {e}")
            return []
    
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
        self.api_key = api_key
        self.site_name = site_name
        self.base_url = f"https://{site_name}.chargebee.com/api/v2"
        self.headers = {
            'Authorization': f'Basic {api_key}',
            'Content-Type': 'application/json'
        }
    
    async def get_subscriptions(self, status: str = None) -> List[Dict]:
        """Fetch subscriptions with optional status filter"""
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
            return []
    
    def _format_subscription(self, sub: Dict) -> Dict:
        """Format subscription for dashboard"""
        return {
            'id': sub['id'],
            'customer_id': sub['customer_id'],
            'plan_id': sub['plan_id'],
            'status': sub['status'],
            'mrr': sub.get('mrr', 0) / 100,  # Convert cents
            'created_at': datetime.fromtimestamp(sub['created_at']),
            'trial_end': datetime.fromtimestamp(sub['trial_end']) if sub.get('trial_end') else None,
            'next_billing_at': datetime.fromtimestamp(sub['next_billing_at']) if sub.get('next_billing_at') else None
        }
    
    async def get_invoices(self, status: str = None) -> List[Dict]:
        """Fetch invoices with optional status filter"""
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
            return []
    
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

class WorkflowEngine:
    """Custom Python workflows for automation"""
    
    def __init__(self, stripe_client: StripeIntegration, chargebee_client: ChargebeeIntegration):
        self.stripe = stripe_client
        self.chargebee = chargebee_client
        self.alerts = []
    
    async def reconcile_payments(self) -> Dict[str, Any]:
        """Reconcile payments between Stripe and Chargebee"""
        logger.info("Starting payment reconciliation...")
        
        # Get data from both systems
        stripe_payments = await self.stripe.get_payment_intents()
        chargebee_invoices = await self.chargebee.get_invoices(status='paid')
        
        # Create lookup dictionaries
        stripe_by_customer = defaultdict(list)
        for payment in stripe_payments:
            if payment['customer_id']:
                stripe_by_customer[payment['customer_id']].append(payment)
        
        chargebee_by_customer = defaultdict(list)
        for invoice in chargebee_invoices:
            chargebee_by_customer[invoice['customer_id']].append(invoice)
        
        # Find discrepancies
        discrepancies = []
        all_customers = set(stripe_by_customer.keys()) | set(chargebee_by_customer.keys())
        
        for customer_id in all_customers:
            stripe_total = sum(p['amount'] for p in stripe_by_customer[customer_id])
            chargebee_total = sum(i['amount'] for i in chargebee_by_customer[customer_id])
            
            if abs(stripe_total - chargebee_total) > 0.01:  # Allow for rounding
                discrepancies.append({
                    'customer_id': customer_id,
                    'stripe_total': stripe_total,
                    'chargebee_total': chargebee_total,
                    'difference': stripe_total - chargebee_total
                })
        
        # Generate alert if discrepancies found
        if discrepancies:
            alert = Alert(
                id=f"reconciliation_{datetime.now().isoformat()}",
                severity="warning",
                message=f"Found {len(discrepancies)} payment reconciliation discrepancies",
                timestamp=datetime.now(),
                source="workflow"
            )
            self.alerts.append(alert)
        
        return {
            'total_discrepancies': len(discrepancies),
            'discrepancies': discrepancies,
            'last_reconciled': datetime.now()
        }
    
    async def detect_churn_risk(self) -> List[Dict]:
        """Identify customers at risk of churning"""
        subscriptions = await self.chargebee.get_subscriptions()
        failed_payments = await self.stripe.get_failed_payments()
        
        # Simple churn risk scoring
        risk_customers = []
        failed_customer_ids = {p['customer_id'] for p in failed_payments if p['customer_id']}
        
        for sub in subscriptions:
            risk_score = 0
            risk_factors = []
            
            # Failed payments
            if sub['customer_id'] in failed_customer_ids:
                risk_score += 40
                risk_factors.append("Recent failed payment")
            
            # Trial ending soon
            if sub['trial_end'] and sub['trial_end'] - datetime.now() < timedelta(days=3):
                risk_score += 30
                risk_factors.append("Trial ending soon")
            
            # Low engagement (placeholder - would integrate with usage data)
            if sub['mrr'] < 50:  # Low value customers might have higher churn
                risk_score += 20
                risk_factors.append("Low value subscription")
            
            if risk_score >= 50:
                risk_customers.append({
                    'customer_id': sub['customer_id'],
                    'subscription_id': sub['id'],
                    'risk_score': risk_score,
                    'risk_factors': risk_factors,
                    'mrr': sub['mrr']
                })
        
        return sorted(risk_customers, key=lambda x: x['risk_score'], reverse=True)
    
    async def calculate_metrics(self) -> BillingMetrics:
        """Calculate key billing metrics"""
        subscriptions = await self.chargebee.get_subscriptions(status='active')
        failed_payments = await self.stripe.get_failed_payments()
        pending_invoices = await self.chargebee.get_invoices(status='payment_due')
        
        # Calculate MRR and ARR
        mrr = sum(sub['mrr'] for sub in subscriptions)
        arr = mrr * 12
        
        # Calculate churn rate (simplified)
        total_subs = len(subscriptions)
        churned_subs = len(await self.chargebee.get_subscriptions(status='cancelled'))
        churn_rate = (churned_subs / (total_subs + churned_subs)) * 100 if total_subs > 0 else 0
        
        # Placeholder calculations (would need historical data)
        ltv = mrr * 24  # Simplified LTV calculation
        cac = 100  # Placeholder
        revenue_growth = 15.5  # Placeholder
        
        return BillingMetrics(
            mrr=mrr,
            arr=arr,
            churn_rate=churn_rate,
            ltv=ltv,
            cac=cac,
            revenue_growth=revenue_growth,
            failed_payments=len(failed_payments),
            pending_invoices=len(pending_invoices),
            disputed_charges=0,  # Would integrate with dispute data
            reconciliation_discrepancies=0  # Updated by reconciliation workflow
        )

class DashboardApp:
    """Flask application for the billing dashboard"""
    
    def __init__(self):
        self.app = Flask(__name__)
        self.app.config.from_object(Config)
        self.socketio = SocketIO(self.app, cors_allowed_origins="*")
        
        # Initialize integrations
        self.stripe = StripeIntegration(Config.STRIPE_SECRET_KEY)
        self.chargebee = ChargebeeIntegration(Config.CHARGEBEE_API_KEY, Config.CHARGEBEE_SITE_NAME)
        self.workflow = WorkflowEngine(self.stripe, self.chargebee)
        
        self.setup_routes()
        self.setup_background_tasks()
    
    def setup_routes(self):
        """Setup Flask routes"""
        
        @self.app.route('/')
        def dashboard():
            return render_template('dashboard.html')
        
        @self.app.route('/health')
        def health_check():
            return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})
        
        @self.app.route('/api/metrics')
        async def get_metrics():
            metrics = await self.workflow.calculate_metrics()
            return jsonify(asdict(metrics))
        
        @self.app.route('/api/reconciliation')
        async def run_reconciliation():
            result = await self.workflow.reconcile_payments()
            return jsonify(result)
        
        @self.app.route('/api/churn-risk')
        async def get_churn_risk():
            risk_customers = await self.workflow.detect_churn_risk()
            return jsonify(risk_customers)
        
        @self.app.route('/api/alerts')
        def get_alerts():
            return jsonify([asdict(alert) for alert in self.workflow.alerts[-10:]])
        
        @self.app.route('/api/charts/revenue-trend')
        async def revenue_trend_chart():
            # Generate sample data (would use real historical data)
            dates = pd.date_range(start='2024-01-01', end='2024-12-31', freq='M')
            revenue = np.random.randint(50000, 100000, len(dates)) + np.arange(len(dates)) * 2000
            
            fig = go.Figure(data=go.Scatter(
                x=dates,
                y=revenue,
                mode='lines+markers',
                name='Monthly Revenue',
                line=dict(color='#1f77b4', width=3)
            ))
            
            fig.update_layout(
                title='Revenue Trend',
                xaxis_title='Date',
                yaxis_title='Revenue ($)',
                template='plotly_white'
            )
            
            return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    
    def setup_background_tasks(self):
        """Setup background monitoring tasks"""
        
        @self.socketio.on('connect')
        def handle_connect():
            logger.info('Client connected to dashboard')
        
        async def monitor_billing_health():
            """Background task to monitor billing health"""
            while True:
                try:
                    # Run reconciliation
                    reconciliation = await self.workflow.reconcile_payments()
                    
                    # Calculate metrics
                    metrics = await self.workflow.calculate_metrics()
                    
                    # Check for churn risk
                    churn_risk = await self.workflow.detect_churn_risk()
                    
                    # Emit updates to connected clients
                    self.socketio.emit('metrics_update', asdict(metrics))
                    self.socketio.emit('churn_update', churn_risk[:5])  # Top 5 risk customers
                    
                    # Check for critical alerts
                    if metrics.failed_payments > 10:
                        alert = Alert(
                            id=f"failed_payments_{datetime.now().isoformat()}",
                            severity="critical",
                            message=f"High number of failed payments: {metrics.failed_payments}",
                            timestamp=datetime.now(),
                            source="workflow"
                        )
                        self.workflow.alerts.append(alert)
                        self.socketio.emit('new_alert', asdict(alert))
                    
                    await asyncio.sleep(300)  # Run every 5 minutes
                    
                except Exception as e:
                    logger.error(f"Background monitoring error: {e}")
                    await asyncio.sleep(60)
    
    def run(self, host='0.0.0.0', port=5000, debug=False):
        """Run the dashboard application"""
        self.socketio.run(self.app, host=host, port=port, debug=debug)


# Create Flask app instance
app = DashboardApp().app

if __name__ == '__main__':
    dashboard_app = DashboardApp()
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    print("🚀 Starting Financial Operations Dashboard...")
    print(f"📊 Dashboard will be available at: http://localhost:{port}")
    print("🔄 Real-time monitoring active")
    
    dashboard_app.run(host='0.0.0.0', port=port, debug=debug)
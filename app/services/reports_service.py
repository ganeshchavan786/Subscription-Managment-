"""
Advanced Reports Service
Handles all business logic for financial, retention, billing, growth, and usage reports
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from app.models.subscription import Subscription
from app.models.customer import Customer
from app.models.product import Product


def calculate_mrr(db: Session, date: Optional[datetime] = None) -> Dict:
    """
    Calculate Monthly Recurring Revenue (MRR)
    MRR = Sum of all active subscriptions converted to monthly equivalent
    """
    if date is None:
        date = datetime.utcnow()
    
    # Get all active subscriptions
    active_subs = db.query(Subscription).filter(
        Subscription.status == 'active',
        Subscription.start_date <= date
    ).all()
    
    total_mrr = 0.0
    subscription_count = 0
    
    for sub in active_subs:
        product = sub.product
        if not product:
            continue
            
        amount = sub.amount or 0
        billing_cycle = product.billing_cycle.lower() if product.billing_cycle else 'monthly'
        
        # Convert to monthly equivalent
        if billing_cycle == 'monthly':
            monthly_amount = amount
        elif billing_cycle == 'quarterly':
            monthly_amount = amount / 3
        elif billing_cycle == 'semi-annual' or billing_cycle == '6-monthly':
            monthly_amount = amount / 6
        elif billing_cycle == 'yearly':
            monthly_amount = amount / 12
        else:
            monthly_amount = amount  # Default to monthly
        
        total_mrr += monthly_amount
        subscription_count += 1
    
    return {
        'mrr': round(total_mrr, 2),
        'subscription_count': subscription_count,
        'date': date.isoformat()
    }


def calculate_arr(db: Session, date: Optional[datetime] = None) -> Dict:
    """
    Calculate Annual Recurring Revenue (ARR)
    ARR = MRR × 12
    """
    mrr_data = calculate_mrr(db, date)
    arr = mrr_data['mrr'] * 12
    
    return {
        'arr': round(arr, 2),
        'mrr': mrr_data['mrr'],
        'date': mrr_data['date']
    }


def calculate_nrr(db: Session, start_date: datetime, end_date: datetime) -> Dict:
    """
    Calculate Net Revenue Retention (NRR)
    NRR = (Starting MRR + Expansion - Contraction - Churned) / Starting MRR × 100
    """
    # Starting MRR
    starting_mrr_data = calculate_mrr(db, start_date)
    starting_mrr = starting_mrr_data['mrr']
    
    # Ending MRR
    ending_mrr_data = calculate_mrr(db, end_date)
    ending_mrr = ending_mrr_data['mrr']
    
    # Get subscriptions that were active at start
    start_subs = db.query(Subscription).filter(
        Subscription.status == 'active',
        Subscription.start_date <= start_date
    ).all()
    
    # Calculate churned revenue (subscriptions that were active at start but cancelled/expired)
    churned_revenue = 0.0
    expansion_revenue = 0.0
    contraction_revenue = 0.0
    
    for sub in start_subs:
        product = sub.product
        if not product:
            continue
            
        amount = sub.amount or 0
        billing_cycle = product.billing_cycle.lower() if product.billing_cycle else 'monthly'
        
        # Convert to monthly
        if billing_cycle == 'monthly':
            monthly_amount = amount
        elif billing_cycle == 'quarterly':
            monthly_amount = amount / 3
        elif billing_cycle == 'yearly':
            monthly_amount = amount / 12
        else:
            monthly_amount = amount
        
        # Check if subscription was cancelled or expired
        if sub.status in ['cancelled', 'expired']:
            if sub.updated_at and start_date <= sub.updated_at <= end_date:
                churned_revenue += monthly_amount
    
    # Simplified NRR calculation
    # In a real scenario, we'd track upgrades/downgrades separately
    net_revenue = ending_mrr - churned_revenue
    nrr_percentage = (net_revenue / starting_mrr * 100) if starting_mrr > 0 else 0
    
    return {
        'nrr_percentage': round(nrr_percentage, 2),
        'starting_mrr': round(starting_mrr, 2),
        'ending_mrr': round(ending_mrr, 2),
        'churned_revenue': round(churned_revenue, 2),
        'net_revenue': round(net_revenue, 2),
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat()
    }


def calculate_churn_rate(db: Session, start_date: datetime, end_date: datetime) -> Dict:
    """
    Calculate Churn Rate
    Churn Rate = (Churned customers / Total customers at start) × 100
    """
    # Total customers at start of period
    total_customers_start = db.query(Customer).filter(
        Customer.created_at <= start_date
    ).count()
    
    # Customers who churned (have cancelled/expired subscriptions)
    churned_customers = db.query(Customer).join(Subscription).filter(
        Subscription.status.in_(['cancelled', 'expired']),
        Subscription.updated_at >= start_date,
        Subscription.updated_at <= end_date
    ).distinct().count()
    
    churn_rate = (churned_customers / total_customers_start * 100) if total_customers_start > 0 else 0
    
    # Get list of churned customers
    churned_customers_list = db.query(Customer).join(Subscription).filter(
        Subscription.status.in_(['cancelled', 'expired']),
        Subscription.updated_at >= start_date,
        Subscription.updated_at <= end_date
    ).distinct().all()
    
    return {
        'churn_rate': round(churn_rate, 2),
        'churned_customers': churned_customers,
        'total_customers_start': total_customers_start,
        'churned_customers_list': [
            {
                'id': c.id,
                'name': c.name,
                'email': c.email
            } for c in churned_customers_list
        ],
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat()
    }


def calculate_retention_rate(db: Session, start_date: datetime, end_date: datetime) -> Dict:
    """
    Calculate Retention Rate
    Retention Rate = (Customers at end - New customers) / Customers at start × 100
    """
    # Customers at start
    customers_start = db.query(Customer).filter(
        Customer.created_at <= start_date
    ).count()
    
    # New customers in period
    new_customers = db.query(Customer).filter(
        Customer.created_at > start_date,
        Customer.created_at <= end_date
    ).count()
    
    # Customers at end
    customers_end = db.query(Customer).filter(
        Customer.created_at <= end_date
    ).count()
    
    # Retained customers
    retained_customers = customers_end - new_customers
    
    retention_rate = (retained_customers / customers_start * 100) if customers_start > 0 else 0
    
    return {
        'retention_rate': round(retention_rate, 2),
        'customers_start': customers_start,
        'customers_end': customers_end,
        'new_customers': new_customers,
        'retained_customers': retained_customers,
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat()
    }


def calculate_clv(db: Session) -> Dict:
    """
    Calculate Customer Lifetime Value (CLV)
    CLV = Average subscription value × Average customer lifespan
    Lifespan = 1 / Churn rate (if churn rate > 0)
    """
    # Calculate average subscription value
    active_subs = db.query(Subscription).filter(
        Subscription.status == 'active'
    ).all()
    
    total_revenue = 0.0
    count = 0
    
    for sub in active_subs:
        product = sub.product
        if not product:
            continue
            
        amount = sub.amount or 0
        billing_cycle = product.billing_cycle.lower() if product.billing_cycle else 'monthly'
        
        # Convert to monthly
        if billing_cycle == 'monthly':
            monthly_amount = amount
        elif billing_cycle == 'quarterly':
            monthly_amount = amount / 3
        elif billing_cycle == 'yearly':
            monthly_amount = amount / 12
        else:
            monthly_amount = amount
        
        total_revenue += monthly_amount
        count += 1
    
    avg_monthly_value = (total_revenue / count) if count > 0 else 0
    
    # Calculate average churn rate (last 3 months)
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=90)
    churn_data = calculate_churn_rate(db, start_date, end_date)
    monthly_churn_rate = churn_data['churn_rate'] / 3 if churn_data['churn_rate'] > 0 else 0.01
    
    # Average lifespan in months
    avg_lifespan = (1 / monthly_churn_rate) if monthly_churn_rate > 0 else 12
    
    # CLV
    clv = avg_monthly_value * avg_lifespan
    
    return {
        'clv': round(clv, 2),
        'avg_monthly_value': round(avg_monthly_value, 2),
        'avg_lifespan_months': round(avg_lifespan, 2),
        'monthly_churn_rate': round(monthly_churn_rate, 2)
    }


def get_renewal_report(db: Session, days: int = 30) -> Dict:
    """
    Get Renewal Report - Subscriptions renewing in next N days
    """
    today = datetime.utcnow()
    future_date = today + timedelta(days=days)
    
    renewals = db.query(Subscription).filter(
        Subscription.status == 'active',
        Subscription.next_billing_date >= today,
        Subscription.next_billing_date <= future_date
    ).all()
    
    total_revenue = 0.0
    renewal_list = []
    
    for sub in renewals:
        product = sub.product
        customer = sub.customer
        
        if not product or not customer:
            continue
        
        renewal_list.append({
            'subscription_id': sub.id,
            'customer_name': customer.name,
            'customer_email': customer.email,
            'product_name': product.name,
            'amount': sub.amount,
            'next_billing_date': sub.next_billing_date.isoformat() if sub.next_billing_date else None,
            'days_until_renewal': (sub.next_billing_date - today).days if sub.next_billing_date else None
        })
        
        total_revenue += sub.amount or 0
    
    return {
        'renewals_count': len(renewal_list),
        'total_revenue': round(total_revenue, 2),
        'renewals': renewal_list,
        'days': days
    }


def calculate_tax_compliance(db: Session, gst_rate: float = 18.0, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> Dict:
    """
    Calculate Tax Compliance Report (GST)
    """
    if start_date is None:
        start_date = datetime.utcnow().replace(day=1)  # First day of current month
    if end_date is None:
        end_date = datetime.utcnow()
    
    # Get all subscriptions active in the period
    subscriptions = db.query(Subscription).filter(
        Subscription.status == 'active',
        or_(
            Subscription.start_date <= end_date,
            Subscription.next_billing_date >= start_date
        )
    ).all()
    
    total_revenue = 0.0
    
    for sub in subscriptions:
        product = sub.product
        if not product:
            continue
        
        amount = sub.amount or 0
        billing_cycle = product.billing_cycle.lower() if product.billing_cycle else 'monthly'
        
        # Calculate revenue for the period
        if billing_cycle == 'monthly':
            period_revenue = amount
        elif billing_cycle == 'quarterly':
            period_revenue = amount / 3
        elif billing_cycle == 'yearly':
            period_revenue = amount / 12
        else:
            period_revenue = amount
        
        total_revenue += period_revenue
    
    # GST calculation
    taxable_amount = total_revenue
    gst_amount = (taxable_amount * gst_rate) / 100
    total_with_gst = taxable_amount + gst_amount
    
    return {
        'taxable_amount': round(taxable_amount, 2),
        'gst_rate': gst_rate,
        'gst_amount': round(gst_amount, 2),
        'total_with_gst': round(total_with_gst, 2),
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat()
    }


def get_product_performance(db: Session) -> Dict:
    """
    Get Product/Plan Performance Report
    """
    products = db.query(Product).all()
    
    performance_data = []
    
    for product in products:
        # Get subscriptions for this product
        subscriptions = db.query(Subscription).filter(
            Subscription.product_id == product.id
        ).all()
        
        active_count = sum(1 for s in subscriptions if s.status == 'active')
        cancelled_count = sum(1 for s in subscriptions if s.status == 'cancelled')
        expired_count = sum(1 for s in subscriptions if s.status == 'expired')
        
        total_revenue = sum(s.amount or 0 for s in subscriptions)
        active_revenue = sum(s.amount or 0 for s in subscriptions if s.status == 'active')
        
        avg_subscription_value = (total_revenue / len(subscriptions)) if subscriptions else 0
        
        performance_data.append({
            'product_id': product.id,
            'product_name': product.name,
            'price': product.price,
            'billing_cycle': product.billing_cycle,
            'total_subscriptions': len(subscriptions),
            'active_subscriptions': active_count,
            'cancelled_subscriptions': cancelled_count,
            'expired_subscriptions': expired_count,
            'total_revenue': round(total_revenue, 2),
            'active_revenue': round(active_revenue, 2),
            'avg_subscription_value': round(avg_subscription_value, 2)
        })
    
    # Sort by active revenue (descending)
    performance_data.sort(key=lambda x: x['active_revenue'], reverse=True)
    
    return {
        'products': performance_data,
        'total_products': len(performance_data)
    }


def get_dunning_report(db: Session) -> Dict:
    """
    Get Dunning Report (Failed Payments)
    Note: Currently we don't track payment status, so this is a placeholder
    """
    # For now, return subscriptions that are past due (next_billing_date passed but still active)
    today = datetime.utcnow()
    
    overdue_subs = db.query(Subscription).filter(
        Subscription.status == 'active',
        Subscription.next_billing_date < today
    ).all()
    
    failed_payments = []
    
    for sub in overdue_subs:
        customer = sub.customer
        product = sub.product
        
        if not customer or not product:
            continue
        
        days_overdue = (today - sub.next_billing_date).days if sub.next_billing_date else 0
        
        failed_payments.append({
            'subscription_id': sub.id,
            'customer_name': customer.name,
            'customer_email': customer.email,
            'product_name': product.name,
            'amount': sub.amount,
            'next_billing_date': sub.next_billing_date.isoformat() if sub.next_billing_date else None,
            'days_overdue': days_overdue
        })
    
    return {
        'failed_payments_count': len(failed_payments),
        'total_amount_at_risk': round(sum(p['amount'] or 0 for p in failed_payments), 2),
        'failed_payments': failed_payments
    }


def get_expiry_report(db: Session, financial_year: Optional[str] = None, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> Dict:
    """
    Get Expiry Report - Expired subscriptions
    Can filter by financial year (e.g., "2024-25") or custom date range
    Financial year in India: April 1 to March 31
    """
    # Determine date range based on financial year or provided dates
    if financial_year:
        # Parse financial year (e.g., "2024-25" or "2024" or "current")
        if financial_year == 'current':
            # Use current financial year
            today = datetime.utcnow()
            if today.month >= 4:
                year_start = today.year
            else:
                year_start = today.year - 1
        elif '-' in financial_year:
            year_start = int(financial_year.split('-')[0])
        else:
            year_start = int(financial_year)
        
        # Financial year in India: April 1 to March 31
        fy_start = datetime(year_start, 4, 1)
        fy_end = datetime(year_start + 1, 3, 31, 23, 59, 59)
        
        start_date = fy_start
        end_date = fy_end
    elif not start_date or not end_date:
        # Default to current financial year if nothing specified
        today = datetime.utcnow()
        if today.month >= 4:
            fy_start = datetime(today.year, 4, 1)
            fy_end = datetime(today.year + 1, 3, 31, 23, 59, 59)
        else:
            fy_start = datetime(today.year - 1, 4, 1)
            fy_end = datetime(today.year, 3, 31, 23, 59, 59)
        
        start_date = fy_start
        end_date = fy_end
    
    # Get expired subscriptions in the date range
    expired_subs = db.query(Subscription).filter(
        Subscription.status == 'expired',
        Subscription.end_date >= start_date,
        Subscription.end_date <= end_date
    ).all()
    
    # Also get subscriptions that expired (end_date passed) but status might not be 'expired'
    today = datetime.utcnow()
    additional_expired = db.query(Subscription).filter(
        Subscription.end_date.isnot(None),
        Subscription.end_date >= start_date,
        Subscription.end_date <= end_date,
        Subscription.end_date < today,
        Subscription.status != 'expired'
    ).all()
    
    all_expired = list(expired_subs) + list(additional_expired)
    
    total_revenue_lost = 0.0
    expiry_list = []
    
    for sub in all_expired:
        customer = sub.customer
        product = sub.product
        
        if not customer or not product:
            continue
        
        expiry_list.append({
            'subscription_id': sub.id,
            'customer_name': customer.name,
            'customer_email': customer.email,
            'product_name': product.name,
            'amount': sub.amount,
            'start_date': sub.start_date.isoformat() if sub.start_date else None,
            'end_date': sub.end_date.isoformat() if sub.end_date else None,
            'status': sub.status,
            'days_since_expiry': (today - sub.end_date).days if sub.end_date else None
        })
        
        total_revenue_lost += sub.amount or 0
    
    # Sort by expiry date (most recent first)
    expiry_list.sort(key=lambda x: x['end_date'] or '', reverse=True)
    
    return {
        'expired_count': len(expiry_list),
        'total_revenue_lost': round(total_revenue_lost, 2),
        'financial_year': financial_year or f"{start_date.year}-{str(start_date.year + 1)[-2:]}" if start_date.month >= 4 else f"{start_date.year - 1}-{str(start_date.year)[-2:]}",
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat(),
        'expired_subscriptions': expiry_list
    }


def get_financial_years_list(db: Session) -> List[str]:
    """
    Get list of available financial years
    Includes: Past 3 years, Current year, Future 3 years (total 7 years)
    """
    today = datetime.utcnow()
    current_year = today.year
    current_month = today.month
    
    # Determine current financial year
    if current_month >= 4:
        # Financial year starts in April
        current_fy_start = current_year
    else:
        # Financial year started in previous calendar year
        current_fy_start = current_year - 1
    
    financial_years = []
    
    # Generate past 3 years, current year, and future 3 years (total 7 years)
    for i in range(-3, 4):  # -3, -2, -1, 0, 1, 2, 3
        fy_start = current_fy_start + i
        fy_end = fy_start + 1
        fy = f"{fy_start}-{str(fy_end)[-2:]}"
        financial_years.append(fy)
    
    # Also get financial years from subscription data (if any additional years exist)
    subscriptions = db.query(Subscription).filter(
        Subscription.end_date.isnot(None)
    ).all()
    
    subscription_fy = set()
    for sub in subscriptions:
        if sub.end_date:
            year = sub.end_date.year
            month = sub.end_date.month
            
            # Determine financial year
            if month >= 4:
                fy = f"{year}-{str(year + 1)[-2:]}"
            else:
                fy = f"{year - 1}-{str(year)[-2:]}"
            
            subscription_fy.add(fy)
    
    # Add any additional years from subscriptions that are not in our generated list
    for fy in subscription_fy:
        if fy not in financial_years:
            financial_years.append(fy)
    
    # Sort descending (most recent first)
    financial_years.sort(reverse=True)
    
    return financial_years


def get_monthwise_expiry_report(db: Session, financial_year: Optional[str] = None, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> Dict:
    """
    Get Month-wise Expiry Report
    Shows customer count per month for subscriptions expiring in the selected period
    Includes both expired and future expiries
    """
    # Determine date range based on financial year or provided dates
    if financial_year:
        # Parse financial year (e.g., "2024-25" or "2024" or "current")
        if financial_year == 'current':
            # Use current financial year
            today = datetime.utcnow()
            if today.month >= 4:
                year_start = today.year
            else:
                year_start = today.year - 1
        elif '-' in financial_year:
            year_start = int(financial_year.split('-')[0])
        else:
            year_start = int(financial_year)
        
        # Financial year in India: April 1 to March 31
        fy_start = datetime(year_start, 4, 1)
        fy_end = datetime(year_start + 1, 3, 31, 23, 59, 59)
        
        start_date = fy_start
        end_date = fy_end
    elif not start_date or not end_date:
        # Default to current financial year if nothing specified
        today = datetime.utcnow()
        if today.month >= 4:
            fy_start = datetime(today.year, 4, 1)
            fy_end = datetime(today.year + 1, 3, 31, 23, 59, 59)
        else:
            fy_start = datetime(today.year - 1, 4, 1)
            fy_end = datetime(today.year, 3, 31, 23, 59, 59)
        
        start_date = fy_start
        end_date = fy_end
    
    # Get ALL subscriptions that expire in the date range (both expired and future expiries)
    # This includes active subscriptions that will expire in the selected financial year
    all_expired = db.query(Subscription).filter(
        Subscription.end_date.isnot(None),
        Subscription.end_date >= start_date,
        Subscription.end_date <= end_date
    ).all()
    
    # Month names in English
    month_names_english = {
        1: 'January', 2: 'February', 3: 'March', 4: 'April', 5: 'May',
        6: 'June', 7: 'July', 8: 'August', 9: 'September', 10: 'October',
        11: 'November', 12: 'December'
    }
    
    # Initialize month-wise counts
    month_counts = {i: 0 for i in range(1, 13)}
    month_details = {i: [] for i in range(1, 13)}
    
    total_revenue_lost = 0.0
    
    for sub in all_expired:
        if sub.end_date:
            month = sub.end_date.month
            month_counts[month] += 1
            
            customer = sub.customer
            product = sub.product
            
            if customer and product:
                # Calculate if subscription has already expired or will expire in future
                today = datetime.utcnow()
                is_expired = sub.end_date < today
                status_label = 'Expired' if is_expired else 'Will Expire'
                
                month_details[month].append({
                    'subscription_id': sub.id,
                    'customer_name': customer.name,
                    'customer_email': customer.email,
                    'product_name': product.name,
                    'amount': sub.amount,
                    'expiry_date': sub.end_date.isoformat() if sub.end_date else None,
                    'status': sub.status,
                    'is_expired': is_expired,
                    'status_label': status_label
                })
                
                # Only count as revenue lost if already expired
                if is_expired:
                    total_revenue_lost += sub.amount or 0
    
    # Prepare month-wise data
    monthwise_data = []
    for month_num in range(1, 13):
        monthwise_data.append({
            'month_number': month_num,
            'month_name_english': month_names_english[month_num],
            'customer_count': month_counts[month_num],
            'subscriptions': month_details[month_num]
        })
    
    total_customers = sum(month_counts.values())
    
    # Determine financial year string
    if financial_year:
        fy_string = financial_year
    else:
        if start_date.month >= 4:
            fy_string = f"{start_date.year}-{str(start_date.year + 1)[-2:]}"
        else:
            fy_string = f"{start_date.year - 1}-{str(start_date.year)[-2:]}"
    
    return {
        'financial_year': fy_string,
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat(),
        'monthwise_data': monthwise_data,
        'total_customers': total_customers,
        'total_revenue_lost': round(total_revenue_lost, 2),
        'period_type': 'financial_year' if financial_year else 'custom_range'
    }


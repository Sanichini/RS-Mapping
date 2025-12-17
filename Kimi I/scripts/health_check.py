#!/usr/bin/env python3
"""
Health check script for monitoring applications
"""

import os
import sys
import time
import requests
import json
from datetime import datetime

def check_url(url, timeout=30, expected_status_codes=[200, 201]):
    """Check if URL is healthy"""
    try:
        start_time = time.time()
        response = requests.get(url, timeout=timeout, allow_redirects=True)
        response_time = time.time() - start_time
        
        is_healthy = response.status_code in expected_status_codes
        
        return {
            'url': url,
            'status_code': response.status_code,
            'response_time': round(response_time, 3),
            'is_healthy': is_healthy,
            'timestamp': datetime.now().isoformat(),
            'error': None
        }
    except requests.exceptions.RequestException as e:
        return {
            'url': url,
            'status_code': None,
            'response_time': None,
            'is_healthy': False,
            'timestamp': datetime.now().isoformat(),
            'error': str(e)
        }

def check_ssl_certificate(domain):
    """Check SSL certificate validity"""
    try:
        import ssl
        import socket
        
        context = ssl.create_default_context()
        with socket.create_connection((domain, 443), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=domain) as ssock:
                cert = ssock.getpeercert()
                return {
                    'domain': domain,
                    'valid': True,
                    'issuer': cert.get('issuer', [{}])[0].get('organizationName', 'Unknown'),
                    'expires': cert.get('notAfter', 'Unknown')
                }
    except Exception as e:
        return {
            'domain': domain,
            'valid': False,
            'error': str(e)
        }

def check_database_connection():
    """Check database connectivity"""
    db_url = os.environ.get('DATABASE_URL')
    if not db_url:
        return None
    
    try:
        import sqlalchemy
        engine = sqlalchemy.create_engine(db_url)
        with engine.connect() as connection:
            connection.execute("SELECT 1")
        return {
            'type': 'database',
            'status': 'healthy',
            'url': db_url.split('@')[1] if '@' in db_url else db_url
        }
    except Exception as e:
        return {
            'type': 'database',
            'status': 'unhealthy',
            'error': str(e)
        }

def send_to_slack(webhook_url, message):
    """Send notification to Slack"""
    try:
        payload = {
            'text': message,
            'username': 'Health Check Bot',
            'icon_emoji': ':robot_face:',
            'timestamp': datetime.now().isoformat()
        }
        response = requests.post(webhook_url, json=payload, timeout=10)
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Failed to send Slack notification: {e}")
        return False

def main():
    environment = os.environ.get('ENVIRONMENT', 'production')
    health_check_urls = os.environ.get('HEALTH_CHECK_URLS', '').split(',')
    slack_webhook = os.environ.get('SLACK_WEBHOOK_URL')
    
    if not health_check_urls or health_check_urls == ['']:
        print("❌ No URLs to check. Set HEALTH_CHECK_URLS environment variable.")
        sys.exit(1)
    
    print(f"🔍 Starting health check for {environment} environment...")
    
    results = []
    failed_checks = []
    
    # Check URLs
    for url in health_check_urls:
        url = url.strip()
        if url:
            print(f"Checking {url}...")
            result = check_url(url)
            results.append(result)
            
            if not result['is_healthy']:
                failed_checks.append(result)
    
    # Check SSL certificates
    domains = set()
    for url in health_check_urls:
        if url.startswith('http'):
            from urllib.parse import urlparse
            parsed = urlparse(url)
            if parsed.netloc:
                domains.add(parsed.netloc)
    
    ssl_results = []
    for domain in domains:
        print(f"Checking SSL for {domain}...")
        ssl_result = check_ssl_certificate(domain)
        ssl_results.append(ssl_result)
        
        if not ssl_result['valid']:
            failed_checks.append({
                'type': 'ssl',
                'domain': domain,
                'error': ssl_result.get('error', 'SSL validation failed')
            })
    
    # Check database
    db_result = check_database_connection()
    if db_result:
        results.append(db_result)
        if db_result['status'] == 'unhealthy':
            failed_checks.append(db_result)
    
    # Summary
    total_checks = len(results)
    failed_count = len(failed_checks)
    passed_count = total_checks - failed_count
    
    print(f"\n📊 Health Check Summary:")
    print(f"   ✅ Passed: {passed_count}")
    print(f"   ❌ Failed: {failed_count}")
    print(f"   📝 Total: {total_checks}")
    
    # Send notifications if there are failures
    if failed_checks and slack_webhook:
        message = f"🚨 Health Check Alert - {environment}\n"
        message += f"Failed checks: {failed_count}/{total_checks}\n\n"
        
        for check in failed_checks[:5]:  # Limit to first 5 failures
            if 'url' in check:
                message += f"• {check['url']} - {check.get('error', 'Connection failed')}\n"
            elif 'domain' in check:
                message += f"• SSL {check['domain']} - {check.get('error', 'SSL error')}\n"
            else:
                message += f"• {check.get('type', 'Unknown')} - {check.get('error', 'Unknown error')}\n"
        
        send_to_slack(slack_webhook, message)
    
    # Save results to file
    output_file = f"health_check_{environment}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, 'w') as f:
        json.dump({
            'environment': environment,
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'total': total_checks,
                'passed': passed_count,
                'failed': failed_count
            },
            'results': results,
            'ssl_results': ssl_results,
            'failed_checks': failed_checks
        }, f, indent=2)
    
    print(f"💾 Results saved to: {output_file}")
    
    # Exit with error code if any checks failed
    sys.exit(0 if failed_count == 0 else 1)

if __name__ == '__main__':
    main()
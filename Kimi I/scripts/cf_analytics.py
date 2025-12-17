#!/usr/bin/env python3
"""
Cloudflare Analytics Script
"""

import os
import sys
import requests
import json
from datetime import datetime, timedelta

def get_cloudflare_analytics(zone_id, api_token):
    """Get analytics data from Cloudflare API"""
    headers = {
        'Authorization': f'Bearer {api_token}',
        'Content-Type': 'application/json'
    }
    
    # Get zone analytics
    end_time = datetime.now()
    start_time = end_time - timedelta(hours=24)
    
    params = {
        'start': int(start_time.timestamp()),
        'end': int(end_time.timestamp()),
        'metrics': 'requests,cacheRatio,bytes,bandwidth,pageViews,uniqueVisitors'
    }
    
    try:
        response = requests.get(
            f'https://api.cloudflare.com/client/v4/zones/{zone_id}/analytics/dashboard',
            headers=headers,
            params=params,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            return data.get('result', {})
        else:
            print(f"❌ Failed to get analytics for zone {zone_id}: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error getting analytics for zone {zone_id}: {str(e)}")
        return None

def get_zone_info(zone_id, api_token):
    """Get zone information"""
    headers = {
        'Authorization': f'Bearer {api_token}',
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.get(
            f'https://api.cloudflare.com/client/v4/zones/{zone_id}',
            headers=headers,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            return data.get('result', {})
        else:
            print(f"❌ Failed to get zone info for {zone_id}: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error getting zone info for {zone_id}: {str(e)}")
        return None

def get_security_events(zone_id, api_token):
    """Get security events for a zone"""
    headers = {
        'Authorization': f'Bearer {api_token}',
        'Content-Type': 'application/json'
    }
    
    # Get events from last 24 hours
    end_time = datetime.now()
    start_time = end_time - timedelta(hours=24)
    
    params = {
        'start': int(start_time.timestamp()),
        'end': int(end_time.timestamp()),
        'limit': 100
    }
    
    try:
        response = requests.get(
            f'https://api.cloudflare.com/client/v4/zones/{zone_id}/security/events',
            headers=headers,
            params=params,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            return data.get('result', [])
        else:
            print(f"❌ Failed to get security events for zone {zone_id}: {response.status_code}")
            return []
    except Exception as e:
        print(f"❌ Error getting security events for zone {zone_id}: {str(e)}")
        return []

def generate_analytics_report(zone_ids, api_token):
    """Generate comprehensive analytics report"""
    report = {
        'timestamp': datetime.now().isoformat(),
        'zones': {}
    }
    
    for zone_id in zone_ids:
        zone_info = get_zone_info(zone_id, api_token)
        if not zone_info:
            continue
        
        zone_name = zone_info.get('name', zone_id)
        print(f"📊 Analyzing zone: {zone_name}")
        
        analytics = get_cloudflare_analytics(zone_id, api_token)
        security_events = get_security_events(zone_id, api_token)
        
        report['zones'][zone_id] = {
            'name': zone_name,
            'status': zone_info.get('status'),
            'plan': zone_info.get('plan', {}).get('name'),
            'analytics': analytics,
            'security_events': security_events,
            'security_summary': {
                'total_events': len(security_events),
                'blocked_requests': len([e for e in security_events if e.get('action') == 'block']),
                'challenged_requests': len([e for e in security_events if e.get('action') == 'challenge'])
            }
        }
    
    return report

def save_report(report, filename=None):
    """Save analytics report to file"""
    if not filename:
        filename = f"cf_analytics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    with open(filename, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"💾 Analytics report saved to: {filename}")
    return filename

def print_summary(report):
    """Print analytics summary"""
    print("\n" + "="*60)
    print("📈 Cloudflare Analytics Summary")
    print("="*60)
    
    for zone_id, zone_data in report['zones'].items():
        print(f"\n🌐 Zone: {zone_data['name']}")
        print(f"   Status: {zone_data['status']}")
        print(f"   Plan: {zone_data['plan']}")
        
        if zone_data['analytics']:
            totals = zone_data['analytics'].get('totals', {})
            print(f"   📊 Requests: {totals.get('requests', 'N/A')}")
            print(f"   📈 Page Views: {totals.get('pageViews', 'N/A')}")
            print(f"   👥 Unique Visitors: {totals.get('uniqueVisitors', 'N/A')}")
            print(f"   💾 Bandwidth: {totals.get('bandwidth', 'N/A')} bytes")
            print(f"   💿 Cache Ratio: {totals.get('cacheRatio', 'N/A')}%")
        
        security = zone_data['security_summary']
        print(f"   🛡️  Security Events: {security['total_events']}")
        print(f"      • Blocked: {security['blocked_requests']}")
        print(f"      • Challenged: {security['challenged_requests']}")

def main():
    api_token = os.environ.get('CLOUDFLARE_API_TOKEN')
    zone_ids_str = os.environ.get('ZONE_IDS', '')
    
    if not api_token:
        print("❌ CLOUDFLARE_API_TOKEN environment variable not set")
        sys.exit(1)
    
    if not zone_ids_str:
        print("❌ ZONE_IDS environment variable not set")
        sys.exit(1)
    
    zone_ids = [zone_id.strip() for zone_id in zone_ids_str.split(',') if zone_id.strip()]
    
    if not zone_ids:
        print("❌ No valid zone IDs provided")
        sys.exit(1)
    
    print("🚀 Starting Cloudflare Analytics Collection...")
    
    # Generate report
    report = generate_analytics_report(zone_ids, api_token)
    
    # Print summary
    print_summary(report)
    
    # Save report
    filename = save_report(report)
    
    print(f"\n✅ Analytics collection completed!")

if __name__ == '__main__':
    main()
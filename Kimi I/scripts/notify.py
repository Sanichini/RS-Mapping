#!/usr/bin/env python3
"""
Notification script for sending alerts
"""

import argparse
import requests
import json
import os
from datetime import datetime

def send_slack_notification(webhook_url, message, channel=None, username=None):
    """Send notification to Slack"""
    payload = {
        'text': message,
        'username': username or 'Notification Bot',
        'icon_emoji': ':robot_face:',
        'timestamp': datetime.now().isoformat()
    }
    
    if channel:
        payload['channel'] = channel
    
    try:
        response = requests.post(webhook_url, json=payload, timeout=10)
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Failed to send Slack notification: {e}")
        return False

def send_discord_notification(webhook_url, message, username=None):
    """Send notification to Discord"""
    payload = {
        'content': message,
        'username': username or 'Notification Bot',
        'timestamp': datetime.now().isoformat()
    }
    
    try:
        response = requests.post(webhook_url, json=payload, timeout=10)
        return response.status_code == 204
    except Exception as e:
        print(f"❌ Failed to send Discord notification: {e}")
        return False

def send_teams_notification(webhook_url, message, title=None):
    """Send notification to Microsoft Teams"""
    payload = {
        '@type': 'MessageCard',
        '@context': 'https://schema.org/extensions',
        'summary': title or 'Notification',
        'themeColor': '0072C6',
        'sections': [{
            'activityTitle': title or 'Notification',
            'activitySubtitle': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'text': message
        }]
    }
    
    try:
        response = requests.post(webhook_url, json=payload, timeout=10)
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Failed to send Teams notification: {e}")
        return False

def send_email_notification(smtp_config, to_email, subject, message):
    """Send email notification"""
    try:
        import smtplib
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        
        msg = MIMEMultipart()
        msg['From'] = smtp_config['from_email']
        msg['To'] = to_email
        msg['Subject'] = subject
        
        msg.attach(MIMEText(message, 'plain'))
        
        server = smtplib.SMTP(smtp_config['host'], smtp_config['port'])
        if smtp_config.get('tls'):
            server.starttls()
        server.login(smtp_config['username'], smtp_config['password'])
        
        text = msg.as_string()
        server.sendmail(smtp_config['from_email'], to_email, text)
        server.quit()
        
        return True
    except Exception as e:
        print(f"❌ Failed to send email notification: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description='Send notifications')
    parser.add_argument('--message', required=True, help='Message to send')
    parser.add_argument('--webhook-url', help='Webhook URL for Slack/Discord/Teams')
    parser.add_argument('--type', choices=['slack', 'discord', 'teams', 'email'], 
                       default='slack', help='Notification type')
    parser.add_argument('--channel', help='Slack channel')
    parser.add_argument('--username', help='Bot username')
    parser.add_argument('--title', help='Message title (for Teams)')
    parser.add_argument('--to-email', help='Recipient email (for email)')
    parser.add_argument('--subject', help='Email subject')
    
    args = parser.parse_args()
    
    success = False
    
    if args.type == 'slack':
        webhook_url = args.webhook_url or os.environ.get('SLACK_WEBHOOK_URL')
        if not webhook_url:
            print("❌ Slack webhook URL not provided")
            sys.exit(1)
        success = send_slack_notification(webhook_url, args.message, args.channel, args.username)
    
    elif args.type == 'discord':
        webhook_url = args.webhook_url or os.environ.get('DISCORD_WEBHOOK_URL')
        if not webhook_url:
            print("❌ Discord webhook URL not provided")
            sys.exit(1)
        success = send_discord_notification(webhook_url, args.message, args.username)
    
    elif args.type == 'teams':
        webhook_url = args.webhook_url or os.environ.get('TEAMS_WEBHOOK_URL')
        if not webhook_url:
            print("❌ Teams webhook URL not provided")
            sys.exit(1)
        success = send_teams_notification(webhook_url, args.message, args.title)
    
    elif args.type == 'email':
        smtp_config = {
            'host': os.environ.get('SMTP_HOST', 'smtp.gmail.com'),
            'port': int(os.environ.get('SMTP_PORT', '587')),
            'username': os.environ.get('SMTP_USERNAME'),
            'password': os.environ.get('SMTP_PASSWORD'),
            'from_email': os.environ.get('SMTP_FROM_EMAIL'),
            'tls': True
        }
        
        if not all([smtp_config['username'], smtp_config['password'], 
                   smtp_config['from_email'], args.to_email, args.subject]):
            print("❌ Missing email configuration")
            sys.exit(1)
        
        success = send_email_notification(smtp_config, args.to_email, args.subject, args.message)
    
    if success:
        print("✅ Notification sent successfully!")
        sys.exit(0)
    else:
        print("❌ Failed to send notification!")
        sys.exit(1)

if __name__ == '__main__':
    main()
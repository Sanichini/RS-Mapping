#!/usr/bin/env python3
"""
Backup system for Cloudflare R2
"""

import os
import sys
import zipfile
import tempfile
import shutil
from datetime import datetime
from pathlib import Path
import boto3
import requests
import subprocess

def create_backup_archive(source_dir, backup_type='full'):
    """Create backup archive"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_name = f"backup_{backup_type}_{timestamp}.zip"
    
    with tempfile.TemporaryDirectory() as temp_dir:
        backup_path = os.path.join(temp_dir, backup_name)
        
        with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            source_path = Path(source_dir)
            
            if backup_type == 'database':
                # Backup only database-related files
                db_files = ['*.sql', '*.db', '*.sqlite', 'migrations/*']
                for pattern in db_files:
                    for file_path in source_path.rglob(pattern):
                        if file_path.is_file():
                            arcname = file_path.relative_to(source_path)
                            zipf.write(file_path, arcname)
            
            elif backup_type == 'assets':
                # Backup only asset files
                asset_dirs = ['assets/', 'images/', 'uploads/', 'static/']
                for asset_dir in asset_dirs:
                    asset_path = source_path / asset_dir
                    if asset_path.exists():
                        for file_path in asset_path.rglob('*'):
                            if file_path.is_file():
                                arcname = file_path.relative_to(source_path)
                                zipf.write(file_path, arcname)
            
            else:  # full backup
                # Backup everything except node_modules, .git, etc.
                exclude_dirs = {'.git', 'node_modules', '__pycache__', '.env', 'venv', '.venv'}
                for file_path in source_path.rglob('*'):
                    if (file_path.is_file() and 
                        not any(exclude_dir in str(file_path) for exclude_dir in exclude_dirs)):
                        arcname = file_path.relative_to(source_path)
                        zipf.write(file_path, arcname)
        
        return backup_path

def backup_database():
    """Backup database if DATABASE_URL is provided"""
    db_url = os.environ.get('DATABASE_URL')
    if not db_url:
        return None
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    db_backup_name = f"database_backup_{timestamp}.sql"
    
    with tempfile.NamedTemporaryFile(mode='w+', suffix='.sql', delete=False) as f:
        # This is a simplified example - adjust based on your database type
        if 'postgres' in db_url:
            cmd = ['pg_dump', db_url, '-f', f.name]
        elif 'mysql' in db_url:
            cmd = ['mysqldump', '--databases', db_url, '-r', f.name]
        else:
            print("⚠️  Unsupported database type for backup")
            return None
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return f.name
        except subprocess.CalledProcessError as e:
            print(f"❌ Database backup failed: {e}")
            return None

def upload_to_r2(file_path, bucket_name):
    """Upload backup to R2"""
    try:
        client = boto3.client(
            service_name='s3',
            endpoint_url=os.environ.get('R2_ENDPOINT_URL'),
            aws_access_key_id=os.environ.get('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=os.environ.get('AWS_SECRET_ACCESS_KEY'),
            region_name='auto'
        )
        
        key = f"backups/{os.path.basename(file_path)}"
        
        with open(file_path, 'rb') as f:
            client.put_object(
                Bucket=bucket_name,
                Key=key,
                Body=f,
                ContentType='application/zip',
                StorageClass='STANDARD'
            )
        
        print(f"✅ Backup uploaded: {key}")
        return True
    except Exception as e:
        print(f"❌ Upload failed: {str(e)}")
        return False

def cleanup_old_backups(bucket_name, retention_days=30):
    """Clean up old backups"""
    try:
        client = boto3.client(
            service_name='s3',
            endpoint_url=os.environ.get('R2_ENDPOINT_URL'),
            aws_access_key_id=os.environ.get('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=os.environ.get('AWS_SECRET_ACCESS_KEY'),
            region_name='auto'
        )
        
        cutoff_date = datetime.now() - timedelta(days=retention_days)
        
        response = client.list_objects_v2(
            Bucket=bucket_name,
            Prefix='backups/'
        )
        
        deleted_count = 0
        if 'Contents' in response:
            for obj in response['Contents']:
                obj_date = obj['LastModified'].replace(tzinfo=None)
                if obj_date < cutoff_date:
                    client.delete_object(Bucket=bucket_name, Key=obj['Key'])
                    deleted_count += 1
                    print(f"🗑️  Deleted old backup: {obj['Key']}")
        
        print(f"📊 Cleaned up {deleted_count} old backups")
        return deleted_count
    except Exception as e:
        print(f"❌ Cleanup failed: {str(e)}")
        return 0

def main():
    backup_type = os.environ.get('BACKUP_TYPE', 'full')
    source_dir = os.environ.get('SOURCE_DIR', '.')
    bucket_name = os.environ.get('R2_BUCKET_NAME')
    
    if not bucket_name:
        print("❌ R2_BUCKET_NAME environment variable not set")
        sys.exit(1)
    
    print(f"🚀 Starting {backup_type} backup...")
    
    # Create backup archive
    backup_path = create_backup_archive(source_dir, backup_type)
    
    if backup_path:
        # Upload to R2
        if upload_to_r2(backup_path, bucket_name):
            # Cleanup old backups
            cleanup_old_backups(bucket_name)
            print("✅ Backup completed successfully!")
        else:
            print("❌ Backup upload failed!")
            sys.exit(1)
    else:
        print("❌ Backup creation failed!")
        sys.exit(1)

if __name__ == '__main__':
    from datetime import timedelta  # Import here to avoid issues
    main()
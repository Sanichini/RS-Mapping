#!/usr/bin/env python3
"""
Upload assets to Cloudflare R2 Storage
"""

import os
import sys
import boto3
import mimetypes
from datetime import datetime
from pathlib import Path
import argparse

def create_r2_client():
    """Create R2 client with credentials from environment variables"""
    return boto3.client(
        service_name='s3',
        endpoint_url=os.environ.get('R2_ENDPOINT_URL'),
        aws_access_key_id=os.environ.get('AWS_ACCESS_KEY_ID'),
        aws_secret_access_key=os.environ.get('AWS_SECRET_ACCESS_KEY'),
        region_name='auto'
    )

def upload_file_to_r2(client, local_path, bucket_name, key=None):
    """Upload single file to R2"""
    if key is None:
        key = os.path.basename(local_path)
    
    # Guess content type
    content_type, _ = mimetypes.guess_type(local_path)
    if content_type is None:
        content_type = 'application/octet-stream'
    
    try:
        with open(local_path, 'rb') as file:
            client.put_object(
                Bucket=bucket_name,
                Key=key,
                Body=file,
                ContentType=content_type,
                CacheControl='public, max-age=31536000'
            )
        print(f"✅ Uploaded: {local_path} -> {key}")
        return True
    except Exception as e:
        print(f"❌ Failed to upload {local_path}: {str(e)}")
        return False

def upload_directory_to_r2(client, local_dir, bucket_name, prefix=''):
    """Upload entire directory to R2"""
    local_dir = Path(local_dir)
    uploaded_count = 0
    
    for file_path in local_dir.rglob('*'):
        if file_path.is_file():
            relative_path = file_path.relative_to(local_dir)
            key = f"{prefix}{relative_path}" if prefix else str(relative_path)
            
            if upload_file_to_r2(client, str(file_path), bucket_name, key):
                uploaded_count += 1
    
    return uploaded_count

def sync_to_r2(client, local_dir, bucket_name, prefix=''):
    """Sync local directory to R2 (upload only new/changed files)"""
    local_dir = Path(local_dir)
    uploaded_count = 0
    
    # Get existing objects in bucket
    existing_objects = {}
    try:
        response = client.list_objects_v2(Bucket=bucket_name)
        if 'Contents' in response:
            existing_objects = {obj['Key']: obj['LastModified'] for obj in response['Contents']}
    except:
        pass
    
    for file_path in local_dir.rglob('*'):
        if file_path.is_file():
            relative_path = file_path.relative_to(local_dir)
            key = f"{prefix}{relative_path}" if prefix else str(relative_path)
            
            # Check if file needs updating
            local_mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
            needs_update = True
            
            if key in existing_objects:
                remote_mtime = existing_objects[key].replace(tzinfo=None)
                if local_mtime <= remote_mtime:
                    needs_update = False
            
            if needs_update:
                if upload_file_to_r2(client, str(file_path), bucket_name, key):
                    uploaded_count += 1
            else:
                print(f"⏭️  Skipped (up to date): {key}")
    
    return uploaded_count

def main():
    parser = argparse.ArgumentParser(description='Upload files to Cloudflare R2')
    parser.add_argument('--path', required=True, help='Local file or directory path')
    parser.add_argument('--bucket', default=os.environ.get('R2_BUCKET_NAME'), help='R2 bucket name')
    parser.add_argument('--prefix', default='', help='Key prefix in bucket')
    parser.add_argument('--sync', action='store_true', help='Sync mode (only upload changed files)')
    
    args = parser.parse_args()
    
    # Check required environment variables
    required_vars = ['R2_ENDPOINT_URL', 'AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY']
    missing_vars = [var for var in required_vars if not os.environ.get(var)]
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        sys.exit(1)
    
    if not args.bucket:
        print("❌ Bucket name not provided. Use --bucket or set R2_BUCKET_NAME environment variable")
        sys.exit(1)
    
    # Create R2 client
    client = create_r2_client()
    
    # Perform upload
    path = Path(args.path)
    
    if not path.exists():
        print(f"❌ Path does not exist: {args.path}")
        sys.exit(1)
    
    if path.is_file():
        success = upload_file_to_r2(client, str(path), args.bucket, args.prefix)
        sys.exit(0 if success else 1)
    elif path.is_dir():
        if args.sync:
            count = sync_to_r2(client, str(path), args.bucket, args.prefix)
        else:
            count = upload_directory_to_r2(client, str(path), args.bucket, args.prefix)
        
        print(f"📊 {'Synced' if args.sync else 'Uploaded'} {count} files")
        sys.exit(0 if count > 0 else 1)
    else:
        print(f"❌ Invalid path: {args.path}")
        sys.exit(1)

if __name__ == '__main__':
    main()
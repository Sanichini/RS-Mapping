# 📦 Cloudflare GitHub Actions System - User Guide

## 🎉 ยินดีต้อนรับ!

คุณได้รับระบบ GitHub Actions สำหรับ Cloudflare เต็มรูปแบบแล้ว! ระบบนี้รองรับทุกอย่างตั้งแต่ deployment ไปจนถึง monitoring และ backup

## 📂 ไฟล์ที่คุณได้รับ

### 🚀 GitHub Actions Workflows (3 ไฟล์)

1. **`deploy.yml`** - สำหรับ deployment ไปยัง Cloudflare
   - Deploy ไปยัง Cloudflare Pages
   - Deploy ไปยัง Cloudflare Workers
   - Upload ไปยัง Cloudflare R2
   - Security scanning

2. **`backup.yml`** - สำหรับการ backup
   - Backup อัตโนมัติทุกวันเวลา 2 AM
   - รองรับหลายประเภท (full, database, assets)
   - เก็บบน Cloudflare R2
   - ลบ backup เก่าอัตโนมัติ

3. **`monitoring.yml`** - สำหรับ monitoring
   - Health check ทุก 5 นาที
   - SSL certificate monitoring
   - Performance monitoring
   - Real-time notifications

### 🔧 Configuration Files (2 ไฟล์)

1. **`wrangler.toml`** - ตั้งค่า Cloudflare Workers
2. **`cloudflare-config.json`** - ตั้งค่า Cloudflare services

### 📜 Scripts (5 ไฟล์)

1. **`upload_to_r2.py`** - Upload files ไปยัง R2
2. **`backup.py`** - สร้าง backup
3. **`health_check.py`** - ตรวจสอบสถานะ
4. **`cf_analytics.py`** - ดึง analytics
5. **`notify.py`** - ส่ง notifications

### 📄 Documentation (4 ไฟล์)

1. **`README.md`** - คู่มือการใช้งานหลัก
2. **`SECURITY.md`** - นโยบายความปลอดภัย
3. **`CONTRIBUTING.md`** - วิธีการมีส่วนร่วม
4. **`USER_GUIDE.md`** - คู่มือสำหรับผู้ใช้ (ไฟล์นี้)

### 🔨 Other Files (6 ไฟล์)

1. **`package.json`** - Node.js dependencies
2. **`requirements.txt`** - Python dependencies
3. **`src/worker.js`** - ตัวอย่าง Cloudflare Worker
4. **`.env.example`** - ตัวอย่าง environment variables
5. **`.gitignore`** - Git ignore rules
6. **`USER_GUIDE.md`** - คู่มือนี้

## 🚀 เริ่มต้นใช้งานใน 5 นาที

### 1️⃣ ตั้งค่า Repository

```bash
# 1. สร้าง repository ใหม่บน GitHub
# 2. Upload ไฟล์ทั้งหมดไปยัง repository
# 3. Clone repository ลงเครื่อง
git clone https://github.com/your-username/your-repo.git
cd your-repo
```

### 2️⃣ ตั้งค่า Cloudflare

1. **สร้าง API Token**
   - เข้าไปที่ [Cloudflare Dashboard](https://dash.cloudflare.com/)
   - ไปที่ **My Profile** → **API Tokens**
   - คลิก **Create Token** → **Custom token**
   - ตั้งค่า permissions ตามที่ระบุใน README.md

2. **หา Account ID และ Zone ID**
   - Account ID: อยู่ที่หน้าแรกของ Dashboard
   - Zone ID: ไปที่ **Websites** → เลือก domain

### 3️⃣ ตั้งค่า GitHub Secrets

ไปที่ **Settings** → **Secrets and variables** → **Actions** และเพิ่ม:

```
# Required
CLOUDFLARE_API_TOKEN=your-api-token
CLOUDFLARE_ACCOUNT_ID=your-account-id
CLOUDFLARE_PAGES_PROJECT_NAME=your-project-name

# สำหรับ R2
R2_ACCESS_KEY_ID=your-r2-access-key
R2_SECRET_ACCESS_KEY=your-r2-secret-key
R2_ENDPOINT_URL=https://your-account-id.r2.cloudflarestorage.com
R2_BUCKET_NAME=your-bucket-name

# สำหรับ monitoring
HEALTH_CHECK_URLS=https://your-domain.com
PRODUCTION_URL=https://your-domain.com
ZONE_IDS=your-zone-id
```

### 4️⃣ ปรับแต่ง Configuration

#### แก้ไข `wrangler.toml`
```toml
name = "your-worker-name"
main = "src/worker.js"
compatibility_date = "2024-01-15"

[vars]
ENVIRONMENT = "production"
VERSION = "1.0.0"
```

#### แก้ไข `cloudflare-config.json`
```json
{
    "account_id": "your-account-id",
    "zone_ids": {
        "yourdomain.com": "your-zone-id"
    },
    "pages": {
        "project_name": "your-project-name"
    }
}
```

### 5️⃣ เริ่มต้นใช้งาน

```bash
# 1. Push code ไปยัง GitHub
git add .
git commit -m "feat: initial setup with cloudflare github actions"
git push origin main

# 2. GitHub Actions จะเริ่มทำงานอัตโนมัติ
# 3. ไปที่ Actions tab ใน GitHub เพื่อดูสถานะ
```

## 📖 วิธีใช้งานเบื้องต้น

### 🚀 Deployment

ระบบจะ deploy อัตโนมัติเมื่อคุณ push code ไปยัง branch `main`

### 📊 Monitoring

ระบบจะตรวจสอบสถานะทุก 5 นาที และแจ้งเตือนผ่าน Slack/Discord ถ้ามีปัญหา

### 💾 Backup

ระบบจะสร้าง backup อัตโนมัติทุกวันเวลา 2 AM และเก็บไว้ 30 วัน

### 📈 Analytics

รัน command นี้เพื่อดู analytics:
```bash
python scripts/cf_analytics.py
```

## ⚙️ การใช้ Scripts

### Upload ไปยัง R2
```bash
# Upload directory
python scripts/upload_to_r2.py --path ./dist --bucket my-bucket

# Upload file
python scripts/upload_to_r2.py --path ./file.txt --bucket my-bucket

# Sync mode (upload เฉพาะไฟล์ที่เปลี่ยนแปลง)
python scripts/upload_to_r2.py --path ./dist --bucket my-bucket --sync
```

### สร้าง Backup
```bash
# Full backup
python scripts/backup.py

# Database backup
BACKUP_TYPE=database python scripts/backup.py

# Assets backup
BACKUP_TYPE=assets python scripts/backup.py
```

### Health Check
```bash
# Health check ทันที
python scripts/health_check.py

# Health check สำหรับ staging
ENVIRONMENT=staging python scripts/health_check.py
```

### Send Notifications
```bash
# Slack
python scripts/notify.py --message "Hello World" --type slack

# Discord
python scripts/notify.py --message "Hello World" --type discord

# Email
python scripts/notify.py --message "Hello" --type email \
  --to-email admin@example.com --subject "Test Message"
```

## 🎯 ตัวอย่างการใช้งาน

### 1. Static Website
```bash
# 1. สร้าง static files ในโฟลเดอร์ dist/
# 2. Push ไปยัง GitHub
# 3. GitHub Actions จะ deploy ไปยัง Cloudflare Pages อัตโนมัติ
```

### 2. API บน Workers
```javascript
// แก้ไข src/worker.js ตามต้องการ
// Push ไปยัง GitHub
// GitHub Actions จะ deploy ไปยัง Cloudflare Workers
```

### 3. File Storage บน R2
```bash
# Upload files ด้วย script
python scripts/upload_to_r2.py --path ./assets --bucket my-bucket

# หรือใช้ GitHub Actions อัตโนมัติ
```

## 🔧 Customization

### ปรับแต่ง Workflows

คุณสามารถแก้ไขไฟล์ใน `.github/workflows/` ตามต้องการ:

- เพิ่ม/ลด jobs
- ปรับ schedule
- เปลี่ยน triggers
- เพิ่ม notifications

### ปรับแต่ง Scripts

Scripts ทั้งหมดสามารถแก้ไขได้:
- เพิ่ม functionality
- ปรับ logic
- เพิ่ม error handling
- ปรับ output format

## 📚 Resources

### เอกสารเพิ่มเติม
- [Cloudflare Documentation](https://developers.cloudflare.com/)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [README.md](README.md) - คู่มือการใช้งานฉบับเต็ม

### ชุมชน
- [Contributing Guide](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)

## 🆘 การแก้ไขปัญหา

### ปัญหาที่พบบ่อย

1. **GitHub Actions Failed**
   - ตรวจสอบ GitHub Secrets
   - ตรวจสอบ Cloudflare API Token
   - ดู logs ใน GitHub Actions

2. **Deploy Failed**
   - ตรวจสอบ build process
   - ตรวจสอบ configuration files
   - ตรวจสอบ dependencies

3. **R2 Upload Failed**
   - ตรวจสอบ R2 credentials
   - ตรวจสอบ bucket name
   - ตรวจสอบ network connectivity

### ขอความช่วยเหลือ

- อ่าน [README.md](README.md) สำหรับคำแนะนำฉบับเต็ม
- ตรวจสอบ GitHub Actions logs
- สร้าง issue ใน GitHub repository

## 🎊 ยินดีด้วย!

คุณพร้อมใช้งานระบบ GitHub Actions สำหรับ Cloudflare แล้ว! 🚀

ระบบนี้จะช่วยให้คุณ:
- ✅ Deploy อัตโนมัติ
- ✅ Monitor แบบเรียลไทม์
- ✅ Backup อัตโนมัติ
- ✅ Analytics และ reporting
- ✅ Notifications หลายช่องทาง

---

**สร้างด้วย ❤️ สำหรับ developer community**

ถ้ามีปัญหาหรือคำถาม โปรดอ่าน README.md หรือสร้าง issue ใน GitHub นะครับ!
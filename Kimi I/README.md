# Cloudflare GitHub Actions System

ระบบอัตโนมัติสำหรับการ deploy และจัดการ Cloudflare services ผ่าน GitHub Actions รองรับทั้ง Cloudflare Pages, Workers, R2 Storage, และระบบ monitoring/backup เต็มรูปแบบ

## 📋 สารบัญ

- [คุณสมบัติ](#คุณสมบัติ)
- [การตั้งค่าเริ่มต้น](#การตั้งค่าเริ่มต้น)
- [วิธีการใช้งาน](#วิธีการใช้งาน)
- [Workflows ที่มี](#workflows-ที่มี)
- [Scripts ที่มี](#scripts-ที่มี)
- [ตัวอย่างการใช้งาน](#ตัวอย่างการใช้งาน)
- [การแก้ไขปัญหา](#การแก้ไขปัญหา)
- [คำถามที่พบบ่อย](#คำถามที่พบบ่อย)

## ✨ คุณสมบัติ

### 🚀 Deployment
- **Cloudflare Pages**: สำหรับ static websites
- **Cloudflare Workers**: สำหรับ serverless functions
- **Cloudflare R2**: สำหรับ object storage

### 📊 Monitoring & Health Check
- Health check ทุก 5 นาที
- SSL certificate monitoring
- Performance monitoring with Lighthouse
- Real-time notifications via Slack/Discord/Teams

### 💾 Backup System
- สร้าง backup อัตโนมัติทุกวัน
- รองรับหลายประเภท: full, database, assets
- เก็บ backup บน Cloudflare R2
- ลบ backup เก่าอัตโนมัติ

### 🔐 Security
- Security audit และ vulnerability scanning
- Firewall rule management
- Access control และ permissions

### 📈 Analytics
- Cloudflare Analytics API integration
- Traffic และ performance reporting
- Security events tracking

## 🚀 การตั้งค่าเริ่มต้น

### 1. สร้าง Repository บน GitHub

```bash
# สร้าง repository ใหม่บน GitHub
# จากนั้น clone ลงมา
git clone https://github.com/your-username/your-repo.git
cd your-repo
```

### 2. ตั้งค่า Cloudflare

#### 2.1 สร้าง API Token

1. เข้าไปที่ [Cloudflare Dashboard](https://dash.cloudflare.com/)
2. ไปที่ **My Profile** → **API Tokens**
3. คลิก **Create Token**
4. เลือก **Custom token**

**Permissions ที่ต้องการ:**
- **Zone:Zone:Read** (สำหรับ analytics)
- **Zone:Page Rules:Edit** (สำหรับ page rules)
- **Zone:DNS:Edit** (สำหรับ DNS management)
- **Zone:Firewall Services:Edit** (สำหรับ firewall rules)
- **Account:Cloudflare Pages:Edit** (สำหรับ Pages deployment)
- **Account:R2:Edit** (สำหรับ R2 management)
- **Account:Workers Scripts:Edit** (สำหรับ Workers deployment)

#### 2.2 หา Account ID และ Zone ID

- **Account ID**: อยู่ที่หน้าแรกของ Cloudflare Dashboard (ด้านขวา)
- **Zone ID**: ไปที่ **Websites** → เลือก domain → ดูที่ **API** section

### 3. ตั้งค่า GitHub Secrets

ไปที่ **Settings** → **Secrets and variables** → **Actions** ของ repository แล้วเพิ่ม secrets ต่อไปนี้:

#### Required Secrets:

```
# Cloudflare Configuration
CLOUDFLARE_API_TOKEN=your-api-token-here
CLOUDFLARE_ACCOUNT_ID=your-account-id-here
CLOUDFLARE_PAGES_PROJECT_NAME=your-pages-project-name

# R2 Storage (สำหรับ backup และ file storage)
R2_ACCESS_KEY_ID=your-r2-access-key
R2_SECRET_ACCESS_KEY=your-r2-secret-key
R2_ENDPOINT_URL=https://your-account-id.r2.cloudflarestorage.com
R2_BUCKET_NAME=your-bucket-name

# URLs สำหรับ health check
HEALTH_CHECK_URLS=https://your-domain1.com,https://your-domain2.com
PRODUCTION_URL=https://your-production-domain.com

# Zone IDs สำหรับ analytics
ZONE_IDS=zone-id-1,zone-id-2

# Database (ถ้ามี)
DATABASE_URL=your-database-connection-string

# Notifications (เลือกใช้ตามต้องการ)
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/YOUR/WEBHOOK
TEAMS_WEBHOOK_URL=https://outlook.office.com/webhook/YOUR/WEBHOOK

# Email Configuration (ถ้าต้องการ email notifications)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=your-email@gmail.com
```

### 4. ตั้งค่า Configuration Files

แก้ไขไฟล์ configuration ต่างๆ ให้ตรงกับ project ของคุณ:

#### `wrangler.toml`
```toml
name = "your-worker-name"
main = "src/worker.js"
compatibility_date = "2024-01-15"

[vars]
ENVIRONMENT = "production"
VERSION = "1.0.0"

[[r2_buckets]]
binding = "MY_BUCKET"
bucket_name = "your-bucket-name"
```

#### `cloudflare-config.json`
```json
{
    "account_id": "your-account-id",
    "zone_ids": {
        "yourdomain.com": "your-zone-id"
    },
    "pages": {
        "project_name": "your-pages-project",
        "domains": ["yourdomain.com", "www.yourdomain.com"]
    }
}
```

## 📖 วิธีการใช้งาน

### การ Deploy

#### Deploy อัตโนมัติ (เมื่อ push ไปที่ main/master)

```bash
# Push code ไปที่ main branch
git add .
git commit -m "feat: add new features"
git push origin main

# GitHub Actions จะเริ่มทำงานอัตโนมัติ
```

#### Deploy แบบ Manual (ผ่าน GitHub Actions)

1. ไปที่ **Actions** tab ใน GitHub repository
2. เลือก workflow ที่ต้องการ (เช่น "Deploy to Cloudflare")
3. คลิก **Run workflow**
4. เลือก environment และคลิก **Run workflow**

### การใช้ Scripts

#### Upload files ไปยัง R2

```bash
# Upload single file
python scripts/upload_to_r2.py --path ./dist/index.html --bucket my-bucket

# Upload entire directory
python scripts/upload_to_r2.py --path ./dist --bucket my-bucket --prefix v1/

# Sync mode (upload only changed files)
python scripts/upload_to_r2.py --path ./dist --bucket my-bucket --sync
```

#### สร้าง Backup

```bash
# Full backup (default)
python scripts/backup.py

# Database backup only
BACKUP_TYPE=database python scripts/backup.py

# Assets backup only
BACKUP_TYPE=assets python scripts/backup.py

# กำหนด source directory
SOURCE_DIR=/path/to/project python scripts/backup.py
```

#### Health Check

```bash
# Health check ทันที
python scripts/health_check.py

# Health check สำหรับ staging
ENVIRONMENT=staging python scripts/health_check.py
```

#### ดึง Analytics

```bash
# ดึง analytics จาก Cloudflare
python scripts/cf_analytics.py
```

#### Send Notifications

```bash
# Send Slack notification
python scripts/notify.py --message "Deployment completed!" --type slack

# Send Discord notification
python scripts/notify.py --message "Backup completed!" --type discord

# Send email notification
python scripts/notify.py --message "Health check failed!" --type email \
  --to-email admin@example.com --subject "Alert: Health Check Failed"
```

## 📁 Workflows ที่มี

### 1. Deploy to Cloudflare (`deploy.yml`)

**Triggers:**
- Push ไปที่ branch `main` หรือ `master`
- Pull request ไปที่ branch `main` หรือ `master`
- Manual trigger (workflow_dispatch)

**Jobs:**
- **test**: รัน tests และ linting
- **deploy-cloudflare-pages**: Deploy ไปยัง Cloudflare Pages
- **deploy-cloudflare-workers**: Deploy ไปยัง Cloudflare Workers
- **deploy-r2**: Upload assets ไปยัง R2 Storage
- **security-scan**: สแกนหา security vulnerabilities

### 2. Backup to Cloudflare R2 (`backup.yml`)

**Triggers:**
- Schedule: ทุกวันเวลา 2 AM (cron: '0 2 * * *')
- Manual trigger (workflow_dispatch)

**Options:**
- **backup_type**: `full`, `database`, `assets`

### 3. Monitoring & Health Check (`monitoring.yml`)

**Triggers:**
- Schedule: ทุก 5 นาที (cron: '*/5 * * * *')
- Manual trigger (workflow_dispatch)

**Jobs:**
- **health-check**: ตรวจสอบสถานะของ websites
- **performance-check**: ตรวจสอบ performance ด้วย Lighthouse

## 🔧 Scripts ที่มี

### Core Scripts

| Script | คำอธิบาย | การใช้งาน |
|--------|-----------|-----------|
| `upload_to_r2.py` | Upload files ไปยัง Cloudflare R2 | `python scripts/upload_to_r2.py --path ./dist --bucket my-bucket` |
| `backup.py` | สร้าง backup และ upload ไปยัง R2 | `python scripts/backup.py` |
| `health_check.py` | ตรวจสอบสถานะของ websites | `python scripts/health_check.py` |
| `cf_analytics.py` | ดึง analytics จาก Cloudflare | `python scripts/cf_analytics.py` |
| `notify.py` | ส่ง notifications หลายแบบ | `python scripts/notify.py --message "Hello" --type slack` |

### Utility Scripts (ต้องสร้างเพิ่มตามต้องการ)

- `setup.py`: สำหรับ initial setup
- `cleanup.py`: ลบไฟล์เก่า
- `migrate.py`: สำหรับ database migration
- `deploy_config.py`: จัดการ configuration files

## 💡 ตัวอย่างการใช้งาน

### ตัวอย่าง 1: Static Website Deployment

```bash
# 1. สร้าง project structure
mkdir my-static-site
cd my-static-site
npm init -y

# 2. ตั้งค่า GitHub Actions (copy .github/workflows/deploy.yml)
# 3. ตั้งค่า secrets ใน GitHub
# 4. สร้าง static files
# 5. Push ไปที่ GitHub
git add .
git commit -m "initial commit"
git push origin main

# GitHub Actions จะ deploy อัตโนมัติ
```

### ตัวอย่าง 2: API บน Cloudflare Workers

```javascript
// src/worker.js
export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    
    if (url.pathname === '/api/users') {
      return new Response(JSON.stringify({
        users: [
          { id: 1, name: 'John Doe' },
          { id: 2, name: 'Jane Smith' }
        ]
      }), {
        headers: { 'Content-Type': 'application/json' }
      });
    }
    
    return new Response('Not Found', { status: 404 });
  }
};
```

### ตัวอย่าง 3: Automated Backup System

```yaml
# เพิ่มใน .github/workflows/backup.yml
# ระบบจะ backup อัตโนมัติทุกวันเวลา 2 AM
# และเก็บไว้ 30 วัน
```

### ตัวอย่าง 4: Multi-Environment Setup

```yaml
# ใช้ GitHub Environments สำหรับ staging/production
# สามารถกำหนด different secrets สำหรับแต่ละ environment
```

## 🛠️ การแก้ไขปัญหา

### ปัญหาที่พบบ่อย

#### 1. GitHub Actions Failed - Permission Denied

**สาเหตุ:** GitHub secrets ไม่ถูกต้องหรือขาด permissions

**วิธีแก้:**
1. ตรวจสอบว่า API token มี permissions ครบถ้วน
2. ตรวจสอบว่า secrets ใน GitHub ตั้งค่าถูกต้อง
3. ตรวจสอบ Account ID และ Zone ID

#### 2. Deploy Failed - Build Error

**สาเหตุ:** ไฟล์หรือ dependencies ไม่ครบ

**วิธีแก้:**
1. ตรวจสอบว่า `package.json` มี scripts ที่จำเป็น
2. ตรวจสอบว่า dependencies ติดตั้งครบถ้วน
3. ตรวจสอบ build logs ใน GitHub Actions

#### 3. R2 Upload Failed

**สาเหตุ:** R2 credentials ไม่ถูกต้อง

**วิธีแก้:**
1. ตรวจสอบ R2_ACCESS_KEY_ID และ R2_SECRET_ACCESS_KEY
2. ตรวจสอบ R2_ENDPOINT_URL
3. ตรวจสอบว่า bucket มีอยู่จริง

#### 4. Health Check Failed

**สาเหตุ:** Website ไม่สามารถเข้าถึงได้

**วิธีแก้:**
1. ตรวจสอบว่า website ทำงานปกติ
2. ตรวจสอบ DNS settings
3. ตรวจสอบ firewall rules

#### 5. SSL Certificate Error

**สาเหตุ:** SSL certificate หมดอายุหรือไม่ถูกต้อง

**วิธีแก้:**
1. ตรวจสอบ SSL certificate ใน Cloudflare
2. ตรวจสอบว่า Cloudflare SSL/TLS mode ถูกต้อง
3. รอให้ certificate ถูก renew อัตโนมัติ

## ❓ คำถามที่พบบ่อย

### Q: ต้องใช้ GitHub Actions แบบ paid หรือไม่?
**A:** สำหรับ public repositories ใช้ฟรี สำหรับ private repositories มี 2,000 minutes ต่อเดือน

### Q: สามารถใช้กับ Cloudflare free plan ได้ไหม?
**A:** ได้ แต่บาง features (เช่น advanced analytics, custom SSL) อาจใช้ไม่ได้

### Q: สามารถ deploy หลาย environment ได้หรือไม่?
**A:** ได้ ใช้ GitHub Environments สำหรับ staging, production หรือ environment อื่นๆ

### Q: จำเป็นต้องใช้ทุก workflow หรือไม่?
**A:** ไม่จำเป็น เลือกใช้เฉพาะ workflow ที่ต้องการได้

### Q: สามารถใช้กับ framework อะไรได้บ้าง?
**A:** ใช้ได้กับทุก framework (React, Vue, Angular, Svelte, Next.js, Nuxt.js, ฯลฯ)

### Q: จะ monitor หลาย websites ได้อย่างไร?
**A:** เพิ่ม URLs ใน `HEALTH_CHECK_URLS` environment variable (คั่นด้วย comma)

### Q: สามารถ customize workflows ได้หรือไม่?
**A:** ได้ แก้ไขไฟล์ใน `.github/workflows/` ตามต้องการ

### Q: มี dashboard สำหรับดูสถานะไหม?
**A:** ไม่มีในตัว แต่สามารถใช้ GitHub Actions dashboard หรือสร้าง custom dashboard

### Q: จะ backup database อย่างไร?
**A:** ตั้งค่า `DATABASE_URL` environment variable และใช้ `backup.py` script

### Q: สามารถใช้กับ GitLab หรือ CI/CD อื่นได้ไหม?
**A:** ได้ แต่ต้องแปลง GitHub Actions workflows เป็น format ของ CI/CD นั้นๆ

## 📚 เอกสารเพิ่มเติม

### Cloudflare Documentation
- [Cloudflare Pages](https://developers.cloudflare.com/pages/)
- [Cloudflare Workers](https://developers.cloudflare.com/workers/)
- [Cloudflare R2](https://developers.cloudflare.com/r2/)
- [Cloudflare API](https://api.cloudflare.com/)

### GitHub Actions Documentation
- [GitHub Actions](https://docs.github.com/en/actions)
- [Workflow syntax](https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions)
- [Secrets](https://docs.github.com/en/actions/security-guides/encrypted-secrets)

### Python Scripts Documentation
- [boto3 (สำหรับ R2)](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
- [requests](https://requests.readthedocs.io/)

## 🤝 การมีส่วนร่วม

ถ้าคุณต้องการช่วยพัฒนา project นี้:

1. Fork repository
2. สร้าง branch ใหม่ (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add some amazing feature'`)
4. Push ไปที่ branch (`git push origin feature/amazing-feature`)
5. สร้าง Pull Request

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 ขอบคุณ

- [Cloudflare](https://cloudflare.com) สำหรับ services ที่ยอดเยี่ยม
- [GitHub](https://github.com) สำหรับ GitHub Actions
- ทุกคนที่มีส่วนร่วมใน open-source community

## 📞 การสนับสนุน

ถ้าคุณมีปัญหาหรือคำถาม:

1. ตรวจสอบ [คำถามที่พบบ่อย](#คำถามที่พบบ่อย)
2. ตรวจสอบ [การแก้ไขปัญหา](#การแก้ไขปัญหา)
3. สร้าง issue ใน GitHub repository
4. ติดต่อผู้ดูแล

---

**สร้างด้วย ❤️ สำหรับ developer community**

⭐ ถ้า project นี้มีประโยชน์ กรุณาให้ star เป็นกำลังใจ!
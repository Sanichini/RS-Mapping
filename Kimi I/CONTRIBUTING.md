# Contributing to Cloudflare GitHub Actions System

ขอบคุณที่สนใจมีส่วนร่วมใน project นี้! เรายินดีต้อนรับการมีส่วนร่วมจากทุกคน

## 📋 สารบัญ

- [Code of Conduct](#code-of-conduct)
- [How to Contribute](#how-to-contribute)
- [Development Setup](#development-setup)
- [Coding Standards](#coding-standards)
- [Pull Request Process](#pull-request-process)
- [Issue Reporting](#issue-reporting)
- [Documentation](#documentation)

## 🤝 Code of Conduct

### มาตรฐานของชุมชน

- ใช้ภาษาที่สุภาพและเป็นมิตร
- ให้การต้อนรับผู้มีส่วนร่วมทุกคน
- รับฟังความคิดเห็นที่แตกต่าง
- ให้คำแนะนำอย่างสร้างสรรค์

### สิ่งที่ไม่ยอมรับ

- การใช้ภาษาไม่สุภาพ
- การดูหมิ่นหรือคุกคาม
- การโพสต์สเปม
- การละเมิดความเป็นส่วนตัว

## 🚀 How to Contribute

### วิธีการมีส่วนร่วม

1. **Report Bugs**: แจ้ง bugs ที่คุณพบ
2. **Suggest Features**: เสนอ features ใหม่ๆ
3. **Code Contributions**: ช่วยเขียนโค้ด
4. **Documentation**: ช่วยปรับปรุง documentation
5. **Testing**: ช่วยทดสอบระบบ
6. **Translation**: แปล documentation

### ขั้นตอนการมีส่วนร่วม

1. Fork repository
2. สร้าง branch ใหม่
3. ทำการเปลี่ยนแปลง
4. ทดสอบการเปลี่ยนแปลง
5. สร้าง Pull Request
6. รอการ review

## 🛠️ Development Setup

### 1. Fork และ Clone Repository

```bash
# Fork repository บน GitHub
# จากนั้น clone ลงเครื่อง
git clone https://github.com/your-username/cloudflare-github-actions.git
cd cloudflare-github-actions

# เพิ่ม upstream remote
git remote add upstream https://github.com/original-owner/cloudflare-github-actions.git
```

### 2. ตั้งค่า Development Environment

```bash
# ติดตั้ง dependencies
npm install
pip install -r requirements.txt

# ตั้งค่า pre-commit hooks
pre-commit install

# สร้าง environment file
cp .env.example .env
```

### 3. ตั้งค่า Editor

```bash
# ตั้งค่า VS Code extensions
# - ESLint
# - Prettier
# - Python
# - GitLens
```

## 📏 Coding Standards

### JavaScript/Node.js

```javascript
// ใช้ Prettier สำหรับ formatting
// ใช้ ESLint สำหรับ linting
// ใช้ semicolons
// ใช้ single quotes
// ใช้ camelCase สำหรับ variables
// ใช้ PascalCase สำหรับ classes
// ใช้ UPPER_CASE สำหรับ constants

// Example:
const myVariable = 'value';
const API_URL = 'https://api.example.com';

function myFunction() {
  return 'Hello World';
}

class MyClass {
  constructor() {
    this.name = 'MyClass';
  }
}
```

### Python

```python
# ใช้ Black สำหรับ formatting
# ใช้ Flake8 สำหรับ linting
# ใช้ type hints
# ใช้ docstrings
# ใช้ snake_case สำหรับ functions และ variables
# ใช้ PascalCase สำหรับ classes
# ใช้ UPPER_CASE สำหรับ constants

# Example:
from typing import List, Optional

API_URL = "https://api.example.com"


def my_function(name: str) -> str:
    """Return greeting message."""
    return f"Hello, {name}!"


class MyClass:
    """Example class."""
    
    def __init__(self, name: str):
        self.name = name
```

### Git Commit Messages

```bash
# Format: <type>(<scope>): <description>
# Types: feat, fix, docs, style, refactor, test, chore

# Examples:
feat(workflow): add backup automation
fix(script): resolve R2 upload issue
docs(readme): update installation guide
style(worker): format code with prettier
test(health): add SSL certificate tests
chore(deps): update dependencies
```

## 📋 Pull Request Process

### 1. สร้าง Branch

```bash
git checkout -b feature/amazing-feature
# หรือ
git checkout -b fix/bug-fix
```

### 2. ทำการเปลี่ยนแปลง

```bash
# เขียนโค้ด
# รัน tests
npm test
python -m pytest tests/

# รัน linting
npm run lint
flake8 .

# Format code
npm run format
black .
```

### 3. Commit Changes

```bash
git add .
git commit -m "feat(workflow): add backup automation"
```

### 4. Push Branch

```bash
git push origin feature/amazing-feature
```

### 5. สร้าง Pull Request

- ใช้ template ที่มีให้
- ระบุรายละเอียดการเปลี่ยนแปลง
- ระบุ issue ที่เกี่ยวข้อง
- แนบ screenshots ถ้ามี UI เปลี่ยนแปลง

### 6. รอการ Review

- แก้ไขตามคำแนะนำ
- ตอบคำถามจาก reviewers
- อัปเดต branch ให้ทันสมัย

## 🐛 Issue Reporting

### การรายงาน Bugs

```markdown
**Bug Description:**
อธิบาย bug ที่พบ

**Steps to Reproduce:**
1. ขั้นตอนที่ 1
2. ขั้นตอนที่ 2
3. ขั้นตอนที่ 3

**Expected Behavior:**
สิ่งที่ควรเกิดขึ้น

**Actual Behavior:**
สิ่งที่เกิดขึ้นจริง

**Screenshots:**
แนบ screenshots ถ้ามี

**Environment:**
- OS: [e.g., macOS, Windows]
- Node.js version: [e.g., 18.0.0]
- Browser: [e.g., Chrome, Firefox]
```

### การเสนอ Features

```markdown
**Feature Description:**
อธิบาย feature ที่ต้องการ

**Motivation:**
เหตุผลที่ต้องการ feature นี้

**Proposed Solution:**
วิธีการ implement ที่เสนอ

**Alternatives:**
ทางเลือกอื่นที่เคยพิจารณา

**Additional Context:**
ข้อมูลเพิ่มเติม
```

## 📚 Documentation

### การเขียน Documentation

- เขียนให้เข้าใจง่าย
- ใช้ภาษาที่สุภาพ
- ใช้ตัวอย่างประกอบ
- อัปเดต regularly

### Documentation Structure

```
docs/
├── getting-started/
├── tutorials/
├── api-reference/
├── examples/
└── troubleshooting/
```

## 🧪 Testing

### JavaScript Testing

```javascript
// ใช้ Jest สำหรับ testing
// ใช้ coverage threshold 80%
// เขียน tests สำหรับทุก feature

describe('MyFunction', () => {
  test('should return correct value', () => {
    expect(myFunction()).toBe('expected');
  });
});
```

### Python Testing

```python
# ใช้ pytest สำหรับ testing
# ใช้ coverage threshold 80%
# เขียน tests สำหรับทุก function

def test_my_function():
    """Test my_function."""
    result = my_function()
    assert result == "expected"
```

### GitHub Actions Testing

```yaml
# ทดสอบ workflows ก่อน merge
# ใช้ act สำหรับ local testing
# ตรวจสอบ syntax ก่อน commit
```

## 🌟 Recognition

### ผู้มีส่วนร่วม

เราจะระบุชื่อผู้มีส่วนร่วมทุกคนใน:
- README.md
- Release notes
- Hall of Fame

### รางวัล

- 🏆 Top Contributor (รายเดือน)
- 🎯 Bug Hunter (รายเดือน)
- 📚 Documentation Star (รายเดือน)

## 📞 การติดต่อ

### ช่องทางการติดต่อ

- **GitHub Issues**: สำหรับ technical issues
- **GitHub Discussions**: สำหรับ general questions
- **Email**: maintainers@your-domain.com
- **Slack**: #contributors (ถ้ามี)

### ทีม Maintainers

- @maintainer1 - Project Lead
- @maintainer2 - Technical Lead
- @maintainer3 - Documentation Lead

## 📜 License

การมีส่วนร่วมของคุณจะอยู่ภายใต้ MIT License เช่นเดียวกับ project

## 🙏 ขอบคุณ

ขอบคุณทุกคนที่มีส่วนร่วมใน project นี้!

---

**Happy Contributing! 🎉**
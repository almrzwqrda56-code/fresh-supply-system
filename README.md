# FreshSupply Core

مشروع تطبيقي لمقرر هندسة البرمجيات: نظام لإدارة مخزون المنتجات الطازجة، مراقبة درجات الحرارة، إدارة الشحنات، وصلاحيات المستخدمين.

**المتدرب:** رضا محمد المرزوق  
**الرقم التدريبي:** 446138996

## التشغيل

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

افتح `http://127.0.0.1:8000/docs` لتجربة الـ API، وشغّل `python -m pytest` للاختبارات.

## إنشاء حسابات وصلاحيات

- سجّل مستخدمًا عبر `POST /api/auth/register` ثم سجّل الدخول عبر `POST /api/auth/login`.
- انسخ `access_token` إلى زر **Authorize** في Swagger. الحساب الجديد بدور `viewer` افتراضيًا.
- دور `viewer` يقرأ ويتتبع فقط. لإنشاء حساب بدور `warehouse` أو `admin`، عيّن `FRESHSUPPLY_ADMIN_KEY` وأرسل القيمة في ترويسة `X-Admin-Key`.
- رموز الدخول مؤقتة داخل ذاكرة التطبيق وتُلغى عند إعادة تشغيله؛ هذا نموذج تعليمي وليس إعداد مصادقة إنتاجيًا.

## المكونات

- `core/`: إعدادات الاتصال بقاعدة البيانات.
- `models/`, `schemas/`: نماذج SQLAlchemy والتحقق من الطلبات.
- `services/`: منطق المخزون والتخزين والشحنات والمصادقة.
- `routers/`: واجهات REST.
- `tests/`: اختبارات الوحدة والتكامل.
- `docs/`: وثيقة المتطلبات ومخططات التصميم.

متغير `DATABASE_URL` يحدد قاعدة البيانات. القيمة الافتراضية SQLite (`fresh_supply.db`).

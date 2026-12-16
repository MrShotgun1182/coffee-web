## Context
CAT-01 already supports two levels and protects product-bearing leaves.

## Goals / Non-Goals
Keep real product cards and shopping actions. No new admin upload system.

## Decisions
Seed once via historical models. Preserve existing assignments and skip expansion of occupied leaves. Use UUID links to distinguish same-name siblings across branches. Legacy name links remain valid. Fetch active roots and children in bounded queries. Serve local photos with fallback art. Use two columns on desktop and one on phones.

## Default hierarchy
- قهوه / دانه قهوه / قهوه آسیاب‌شده / قهوه فوری
- لبنیات / شیر / خامه / پنیر
- نوشیدنی و بار / سیروپ / نوشیدنی / چای و دمنوش / گرم‌نوش‌ها
- شیرینی و بیکری / بیکری / کرم و شکلات
- تازه‌بار / میوه‌ها / سبزیجات
- مواد پروتئینی / پروتئین بار / فرآورده‌های گوشتی
- خشکبار و عطاری / مغزیجات / عطاری / ادویه
- مواد غذایی / سس / ترشیجات / پنه / ساید
- ظروف و ملزومات / ظروف یک‌بارمصرف / ملزومات
- نظافت و بهداشت / شوینده‌ها / محصولات بهداشتی

## Risks / Trade-offs
Unmatched names use fallback artwork. Rollback retains categories to protect later edits and products.

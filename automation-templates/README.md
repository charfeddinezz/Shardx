# automation-templates

قوالب أتمتة أولية لـ **ShardBrowser Launcher** (تُضاف إلى قسم Automation / تُستدعى عبر SDKs أو MCP server). الغرض منها التشغيل التلقائي المشروط (اختبار، فحص بصمة،weichو-session، أتمتة داخل مشاريع خاصة).

## الملفات

| المسار | النوع | 설명 |
|---|---|---|
| `python/launch_profile.py` | Python SDK | إنشاء ملف من مكتبة، التحقق من البروكسي، تشغيل headless، دخول صفحة، طباعة العنوان والبيانات الجغرافية |
| `node/launch_profile.mjs` | Node SDK | نفس القالب أعلاه بلغة JavaScript |
| `wasm-module/README.md` | WASM module | مرجع إلى القالب الرسمي في `docs/automation-module-example` |
| `mcp/README.md` | MCP server | مرجع إلى `mcp/` (تُحمل من الإعدادات في الواجهة وتُربط بـ Claude Desktop / Cursor) |

## إضافة قالب جديد إلى Automation

1. أنشئ مجلداً باسم القالب تحت `automation-templates/`.
2. أضف ملف `template.json` بالمفتاحات:
   - `name` (اسم القالب)، `description` (وصف)، `type` (`sdk-python` | `sdk-node` | `wasm-module` | `mcp-command`)
   - `run`: الأمر المنفَّذ
   - `needs`: قائمة المتغيرات السرية المطلوبة من المشغل (مثلاً البروكسي، مفاتيح API) — تُستثنى من التصدير تلقائياً
   - `entry`: نقطة البداية في المشروع/القالب
3. من واجهة launcher: **Automation > Import project** واختر ملف القالب المُصدّر.

## إشعار استخدام

هذه القوالب للأتمتة المشروعة (اختبار واجهات، فحص البصمات، جلسات خاصة). مسؤولية الامتثال لشروط خدمة المواقع المستهدفة والقوانين النافذة تقع على المستخدم فقط؛ لا يُستخدم القالب للتحايل على أنظمة كشف الاحتيال أو إنشاء حسابات متعددة لمخالفات المنصات.

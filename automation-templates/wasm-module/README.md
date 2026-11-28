# wasm-module template

قالب وحدة أتمتة WASM لـ ShardBrowser Launcher. القالب المرجعي الرسمي موجود في:

`docs/automation-module-example/` (Crates: lib.rs + sdk.rs + harness)

## الخطوات

1. تثبيت سلسلة الأدوات:
   ```bash
   rustup target add wasm32-unknown-unknown
   ```
2. البناء من داخل مثال المرجع:
   ```bash
   cd docs/automation-module-example
   cargo build --release --target wasm32-unknown-unknown
   ```
3. من واجهةlauncher: **Automation > Modules > Install module** واختر ملف `.wasm` الناتج من:
   `target/wasm32-unknown-unknown/release/*.wasm`
4. تظهر كتل الوحدة في مكتبة الأتمتة تحت مجموعة مستقلة؛ تُستخدم في المشاريع العادية عبر كتلة `module::` كما أي كتلة مدمجة.

ملاحظة: الوحدة لا تمس الصفحة مباشرة؛ تطلب من المُضيف (الlauncher) إجراء إجراء واحد في كل مرة عبر واجهة `do_action` وتُعيد النتيجة.

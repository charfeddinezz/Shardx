# automation-bot

بوت محلي لأتمتة ShardBrowser — يولد مشروعات أتمتة كاملة من نص عادي، بدون أي ذكاء اصطناعي خارجي (لا مفتاح API، لا استدعاء خارجي). يعمل بالقوالب المحلية افتراضياً، ويدعم نموذج لغوي محلي عبر ollama اختيارياً (مثلاً `qwen2.5:0.5b`) لتحسين الفهم فقط.

## المخرجات لكل طلب دردشة

- مشروع أتمتة بصيغة JSON قابل للاستيراد في قسم Automation بالواجهة.
- كود بايثون بلغة SDK (`pip install shardx`).
- كود Node بلغة SDK (`npm i @proxyshard/shardx`).
- هيكل وحدة WASM (`docs/automation-module-example`).

## التشغيل

```bash
cd automation-bot
./run.sh
# واجهة الدردشة: http://localhost:8765
# أو في Codespace افتح المنفذ المنقول 8765 عبر المتصفح
```

## تشغيل النموذج المحلي (اختياري)

```bash
curl -fsSL https://ollama.com/install.sh | sh   # مرة واحدة
./pull-model.sh qwen2.5:0.5b                    # تحميل نموذج محلي (~400 ميغا)
./run.sh                                        # البوت يستخدم النموذج إن وجد
```

## أمثلة عبارات مجربة

- "سجل دخول إلى example.com ثم التقط صورة للشاشة واحفظها"
- "امشِ على جميع الصفحات في site.com/products و اقرأ الأسعار"
- "تحقق من البصمة على browserleaks.com/quic وأبلغني بـ QUIC و WebRTC"
- "املأ نموذج التسجيل بأسماء تجريبية وأرسله"

## الاستيراد فيlauncher

احفظ مخرج JSON في ملف ثم من واجهة launcher اذهب إلى **Automation > Import project** واختر الملف. secrets تُترك فارغة وتُملأ من المشغل عند التشغيل.

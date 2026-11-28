# mcp template

خادم MCP لـ ShardBrowser Launcher يُربط بـ Claude Desktop / Cursor وغيرها من عملاء MCP.

المصدر الرسمي: `mcp/` (تُحمل شفرة الخادم من **الإعدادات > MCP server > Download MCP server** داخل الواجهة، ثم تُثبت تبعياته وتُ.register في عميل MCP).

الأدوات المتوفرة عبر الخادم:
- الملفات: `list_profiles`, `create_profile`, `start_profile`, `stop_profile`, `delete_profile`
- البصمات: `new_fingerprint`, `list_fingerprints`
- البروكسيات: `list_proxies`, `add_proxy`, `delete_proxy`
- المشاريع التلقائية: `list_automation_projects`, `run_automation_project`, `stop_automation_project`, `list_automation_runs`
- الكوكيز: `export_cookies`, `import_cookies`

يبدأ كل ملف عبر نقطة نهاية CDP المحلية (الواجهة الداخلية `127.0.0.1:40325`) ويشترط توكن Bearer JWT من إعدادات واجهة Automation API.

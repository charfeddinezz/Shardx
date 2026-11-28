"""قالب أتمتة أولي بلغة Python لـ ShardBrowser SDK.

يعمل بدون تطبيق سطح المكتب: يُحمّل المحرك + بصمات الأصابع من CDN عند التشغيل الأول.
المتغيرات المطلوبة (تُضبط عبر环境 أو في template.json تحت `needs`):
  SHX_PROXY    — بروكسي اختياري (socks5://user:pass@host:port)
  SHX_TARGET   — عنوان الصفحة المستهدفة (الافتراضي: https://browserleaks.com/quic)
  SHX_TEMPLATE — مكتبة البصمة المستخدمة (الافتراضي: win-rtx4060)
"""

import asyncio
import os

from shardx import ShardX

TEMPLATE_ID = os.getenv("SHX_TEMPLATE", "win-rtx4060")
PROXY = os.getenv("SHX_PROXY")  # None = بدون بروكسي
TARGET = os.getenv("SHX_TARGET", "https://browserleaks.com/quic")


async def main() -> None:
    sdk = ShardX()

    # إنشاء ملف دائم من قوالب المكتبة (مرة واحدة؛ البصمة والثبات يُحفظان).
    profile = sdk.create_profile(TEMPLATE_ID)
    print(f"profile id: {profile.id}")

    # التحقق من البروكسي قبل الربط (إن وُجد).
    if PROXY:
        check = sdk.check_proxy(PROXY)
        print(f"proxy udp_ms={check.get('udp_ms')} quic={check.get('quic_enabled')} "
              f"webrtc={check.get('webrtc_mode')} geo={check.get('geo')}")

    # تشغيل الملف وقيادة المتصفح في جلسة واحدة.
    async with sdk.session(
        profile,
        proxy=PROXY,
        headless=True,
        extra_args=["--no-sandbox", "--disable-dev-shm-usage"],
    ) as browser:
        page = await browser.contexts[0].new_page()
        await page.goto(TARGET, timeout=60_000)
        print(f"title: {await page.title()}")
        print(f"ua: {(await page.evaluate('navigator.userAgent'))[:80]}")
        print(f"cores: {await page.evaluate('navigator.hardwareConcurrency')}")

        sess = browser._shardx
        print(f"geo: {sess.geo}")
        print(f"quic={sess.quic_enabled} webrtc={sess.webrtc_mode}")

    # يُغلق المتصفح والمجلد المؤقت للنقل تلقائياً عند الخروج من الـ context.


asyncio.run(main())

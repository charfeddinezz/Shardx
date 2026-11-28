// قالب أتمتة أولي بلغة Node.js لـ @proxyshard/shardx.
// يعمل بدون تطبيق سطح المكتب؛ يُحمّل المحرك + بصمات الأصابع من CDN عند التشغيل الأول.
// متغيرات البيئة (تُضبط عبر template.json تحت `needs`):
//   SHX_PROXY    — بروكسي اختياري (socks5://user:pass@host:port)
//   SHX_TARGET   — الصفحة المستهدفة (الافتراضي: https://browserleaks.com/quic)
//   SHX_TEMPLATE — مكتبة البصمة (الافتراضي: win-rtx4060)

import { ShardX } from "@proxyshard/shardx";

const TEMPLATE_ID = process.env.SHX_TEMPLATE ?? "win-rtx4060";
const PROXY = process.env.SHX_PROXY ?? null;
const TARGET = process.env.SHX_TARGET ?? "https://browserleaks.com/quic";

async function main() {
  const sdk = new ShardX();

  const profile = await sdk.createProfile(TEMPLATE_ID);
  console.log(`profile id: ${profile.id}`);

  if (PROXY) {
    const check = await sdk.checkProxy(PROXY);
    console.log(
      `proxy udp_ms=${check.udpMs} quic=${check.quicEnabled} ` +
      `webrtc=${check.webrtcMode} geo=${JSON.stringify(check.geo)}`
    );
  }

  const { browser, close } = await sdk.session(profile, {
    proxy: PROXY,
    headless: true,
    extraArgs: ["--no-sandbox", "--disable-dev-shm-usage"],
  });

  try {
    const ctx = browser.contexts()[0];
    const page = await ctx.newPage();
    await page.goto(TARGET, { timeout: 60_000 });
    console.log(`title: ${await page.title()}`);
    console.log(`ua: ${(await page.evaluate("navigator.userAgent")).slice(0, 80)}`);
    console.log(`cores: ${await page.evaluate("navigator.hardwareConcurrency")}`);
  } finally {
    await close();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});

/* Run against a disposable seeded server. See docs/DEMO.md. */
const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { execFileSync } = require("node:child_process");
async function record() {
  const browser = await chromium.launch({
    executablePath:
      process.env.CHROME ||
      "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    headless: true,
  });
  try {
    const page = await browser.newPage({
      viewport: { width: 1440, height: 900 },
    });
    page.setDefaultTimeout(5000);
    const errors = [];
    page.on("pageerror", (e) => {
      console.log(e);
      errors.push(e.message);
    });
    await page.goto("http://127.0.0.1:8431/");
    await page.waitForSelector(".hero");
    await page.screenshot({ path: "/private/tmp/relay-home.png" });
    await page.setViewportSize({ width: 390, height: 844 });
    await page.screenshot({ path: "/private/tmp/relay-mobile.png" });
    await page.setViewportSize({ width: 1440, height: 900 });
    const dest = fs.mkdtempSync("/private/tmp/relay-video-");
    let frames = [],
      last,
      section;
    const click = async (a) =>
      page
        .locator('[data-do="' + a + '"]')
        .first()
        .click();
    async function shot(caption, seconds = 4) {
      await page.waitForSelector("body:not(.busy)");
      await page.waitForTimeout(120);
      await page.evaluate(
        ({ caption, section }) => {
          const el = document.createElement("div");
          el.id = "subtitle";
          el.style.cssText =
            "position:fixed;bottom:0;left:0;width:100%;height:78px;background:#202123;color:white;display:flex;gap:26px;align-items:center;justify-content:center;font-size:22px;z-index:9999";
          const title = document.createElement("b");
          title.textContent = section;
          title.style.cssText =
            "color:#ff9c68;font-size:18px;letter-spacing:.6px";
          el.append(title, document.createTextNode(caption));
          document.body.append(el);
        },
        { caption, section },
      );
      last = path.join(dest, frames.length + ".png");
      await page.screenshot({ path: last });
      await page.evaluate(() => document.querySelector("#subtitle").remove());
      frames.push("file '" + last + "'\nduration " + seconds);
      console.log(frames.length, caption);
    }
    async function begin(i) {
      await page.locator('aside a[href="#lab"]').click();
      await click("scenario-" + (i - 1));
      await page.waitForSelector(".case-title");
    }
    async function reply(msg) {
      await page.fill("#compose textarea", msg);
      await page.click("#compose button");
      await page.waitForSelector("body:not(.busy)");
    }
    async function role(person) {
      await click("profile");
      await click("user-" + person);
      await page.waitForSelector("body:not(.busy)");
    }
    async function action(name, msg) {
      await click(name);
      if (msg) await page.fill("#action textarea", msg);
      await page.click("#action button");
      await page.waitForSelector("body:not(.busy)");
    }
    async function status(expected) {
      await page.waitForSelector("body:not(.busy)");
      assert.equal(
        await page.locator(".content .tag").first().innerText(),
        expected,
      );
    }
    section = "RELAY";
    await shot(
      "From an incomplete request to a verified outcome, in one shared workspace.",
    );
    section = "01   /   INVESTIGATE";
    await begin(1);
    await shot(
      "Maya reports incorrect numbers. Relay checks the sample before asking for more context.",
    );
    await click("tab-Evidence");
    await shot(
      "API logs show ₹13,000. Only ₹10,000 is settled in the ledger.",
      5,
    );
    await reply("Mumbai, July 12. Settled shows 13,000, ledger says 10,000.");
    await status("Review PR");
    await click("tab-Pull request");
    await shot(
      "A local Git branch excludes pending payments. An engineer must review the diff.",
      5,
    );
    await role("sam");
    await page.evaluate(() => window.scrollBy(0, 240));
    await shot(
      "Sam checks the test results before merging in the isolated sandbox.",
    );
    await action("merge");
    await status("Verify");
    await page.evaluate(() => window.scrollTo(0, 0));
    await shot("Replay now matches the ledger. Maya owns the final check.");
    await role("maya");
    await click("confirm");
    await status("Closed");
    await shot(
      "Maya confirms the result. She can reopen this request if the issue returns.",
      3,
    );
    section = "02   /   DEFINE";
    await begin(2);
    await shot(
      "“Improve productivity” leaves the bottleneck and success measure unknown.",
    );
    await reply(
      "Support agents spend 5 minutes writing notes after each call.",
    );
    await reply("Reduce wrap time from 5 to 2 minutes.");
    await shot(
      "Relay remembers the target and asks whether existing templates would be enough.",
      5,
    );
    await reply(
      "Pilot editable summaries in the CRM. Templates miss call-specific details.",
    );
    await status("Approval");
    await click("tab-PRD");
    await shot(
      "A versioned PRD captures the problem, proposed pilot and measurable outcome.",
      5,
    );
    await role("alex");
    await action("approve");
    await click("tab-Tickets");
    await shot(
      "Alex approves. Validation waits for the implementation ticket to finish.",
    );
    section = "03   /   RECLASSIFY";
    await role("maya");
    await begin(3);
    await shot(
      "A 7 PM calling failure could be a bug, policy or campaign setting.",
    );
    await reply("Retail at 7 PM IST");
    await status("Verify");
    await click("tab-Timeline");
    await shot(
      "Retail policy explains the block. The timeline preserves the original bug label.",
      5,
    );
    section = "04   /   RECONCILE";
    await role("alex");
    await begin(4);
    await click("tab-PRD");
    await shot("Alex requests daily CSV reports for all managers.");
    await role("nina");
    await reply("Send weekly reports only to supervisors.");
    await status("Conflict");
    await shot(
      "Nina proposes a narrower audience. Approval pauses with both versions intact.",
      5,
    );
    await action(
      "accept",
      "Supervisors own the weekly review. Limit distribution to that group.",
    );
    await click("tab-PRD");
    await shot(
      "The decision creates a second draft for review. Version one remains available.",
    );
    section = "05   /   RECOVER";
    await role("maya");
    await begin(5);
    await status("Escalated");
    await shot(
      "This report also deducts refunds. The settled-only patch fails its net total check.",
      5,
    );
    await click("tab-Pull request");
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    await shot(
      "The assertion blocks merging. Engineering receives the failed test and candidate diff.",
      5,
    );
    await role("sam");
    await click("tab-Overview");
    await page.evaluate(() => window.scrollTo(0, 0));
    await shot(
      "Sam can investigate, record a blocker or retry. The case stays open.",
      5,
    );
    fs.writeFileSync(
      path.join(dest, "video.txt"),
      frames.join("\n") + "\nfile '" + last + "'\n",
    );
    console.log("Frames", dest);
    execFileSync(require("@ffmpeg-installer/ffmpeg").path, [
      "-y",
      "-loglevel",
      "error",
      "-f",
      "concat",
      "-safe",
      "0",
      "-i",
      path.join(dest, "video.txt"),
      "-vf",
      "fps=15",
      "-c:v",
      "libx264",
      "-preset",
      "veryfast",
      "-crf",
      "18",
      "-pix_fmt",
      "yuv420p",
      "-movflags",
      "+faststart",
      "docs/Relay-demo.mp4",
    ]);

    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
}
record().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});

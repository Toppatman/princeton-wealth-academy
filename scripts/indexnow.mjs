import { fetchWithRetry } from "./indexnow-retry.mjs";

const SITE_URL = "https://princetonwealthacademy.com";
const HOST = new URL(SITE_URL).hostname;
const KEY = "92cc2c61f9484f0a89d4c40e8b9c69e1";
const API_URL = "https://api.indexnow.org/indexnow";
const KEY_LOCATION = `${SITE_URL}/${KEY}.txt`;

async function main() {
  const args = process.argv.slice(2);
  const dryRun = args.includes("--dry-run");

  const urls = [...new Set(
    args
      .filter(arg => arg !== "--dry-run")
      .map(arg => new URL(arg, SITE_URL).href)
  )];

  if (!/^[a-zA-Z0-9-]{8,128}$/.test(KEY)) {
    throw new Error("Configure a valid IndexNow key.");
  }

  if (urls.length === 0) {
    console.log("No changed URLs to submit.");
    return;
  }

  for (const url of urls) {
    if (new URL(url).origin !== SITE_URL) {
      throw new Error(`Invalid website URL: ${url}`);
    }
  }

  console.log(`Found ${urls.length} URL(s) to submit.`);
  urls.forEach(url => console.log(url));

  if (dryRun) {
    console.log("Dry run complete. No URLs submitted.");
    return;
  }

  // Verify that the key is accessible on the live website.
  const verification = await fetchWithRetry(KEY_LOCATION);

  if (
    !verification.ok ||
    (await verification.text()).trim() !== KEY
  ) {
    throw new Error("Live IndexNow key verification failed.");
  }

  // IndexNow supports up to 10,000 URLs per request.
  for (let i = 0; i < urls.length; i += 10000) {
    const response = await fetchWithRetry(API_URL, {
      method: "POST",
      headers: {
        "Content-Type": "application/json; charset=utf-8"
      },
      body: JSON.stringify({
        host: HOST,
        key: KEY,
        keyLocation: KEY_LOCATION,
        urlList: urls.slice(i, i + 10000)
      })
    });

    console.log(`IndexNow response: ${response.status}`);

    if (response.status === 200) {
      console.log("URLs submitted successfully.");
    } else if (response.status === 202) {
      console.log("URLs received. Key validation pending.");
    } else {
      throw new Error(
        `Submission failed: ${response.status} ${await response.text()}`
      );
    }
  }
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});

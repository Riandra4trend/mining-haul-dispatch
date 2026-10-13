import { mkdirSync } from "node:fs";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import type { A as TBeltArray } from "@mobily/ts-belt";
import { type Browser, chromium, type Page } from "playwright-core";

type TShot = { file: string; path: string; prepare: (page: Page) => Promise<void> };
type TDecisionRow = { id: number; method: string; reason: string };
type TDecisionList = { items: TDecisionRow[] };
type TBelt = { A: typeof TBeltArray };

const { A } = createRequire(import.meta.url)("@mobily/ts-belt") as TBelt;

const BASE_URL = process.env.SCREENSHOT_URL ?? "http://127.0.0.1:8000";
const OUT_DIR = fileURLToPath(new URL("../../docs/screenshots/", import.meta.url));
const VIEWPORT = { width: 1440, height: 900 };
const CHANNEL = "chrome";
const SETTLE_MS = 2500;
const COMPARISON_TIMEOUT_MS = 180000;
const OPEN_REASONING = "Open full reasoning";
const CANDIDATES = "Candidates considered";
const DECISIONS_API = "/api/decisions?kind=assign&limit=150";
const DECISIONS_PAGE = "/decisions?kind=assign&decision=";
const BEHIND_PHRASE = " min behind its planned ";
const JOINT_METHOD = "hungarian";

const settle = async (page: Page): Promise<void> => {
	await page.waitForTimeout(SETTLE_MS);
};

const live = async (page: Page): Promise<void> => {
	await page.getByRole("img", { name: /Pit map/ }).waitFor();
	await settle(page);
	await page
		.getByRole("button", { name: /Hauling loaded/ })
		.first()
		.click();
	await page.getByRole("link", { name: OPEN_REASONING }).waitFor();
	await settle(page);
};

const pickDecision = (rows: TDecisionRow[]): number | undefined => {
	const behind = A.filter(rows, (row: TDecisionRow): boolean => row.reason.includes(BEHIND_PHRASE));
	const joint = A.find(behind, (row: TDecisionRow): boolean => row.method === JOINT_METHOD);
	return (joint ?? A.head(behind) ?? A.head(rows))?.id;
};

const decisions = async (page: Page): Promise<void> => {
	const response = await fetch(`${BASE_URL}${DECISIONS_API}`);
	const list = (await response.json()) as TDecisionList;
	await page.goto(`${BASE_URL}${DECISIONS_PAGE}${pickDecision(list.items) ?? ""}`, { waitUntil: "load" });
	await page.getByText(CANDIDATES).waitFor();
	await settle(page);
};

const plan = async (page: Page): Promise<void> => {
	await page.getByRole("img", { name: /Planned haulage flow/ }).waitFor();
	await page.getByRole("slider").fill("20");
	await page.getByRole("button", { name: "Solve plan" }).click();
	await page.getByText("Plan for 20").waitFor();
	await page.evaluate((): void => window.scrollTo(0, 0));
	await settle(page);
};

const payload = async (page: Page): Promise<void> => {
	await page.getByRole("img", { name: /Histogram of payload/ }).waitFor();
	await settle(page);
};

const policies = async (page: Page): Promise<void> => {
	await page
		.getByText("Paired differences against fixed assignment")
		.waitFor({ timeout: COMPARISON_TIMEOUT_MS });
	await settle(page);
};

const SHOTS: TShot[] = [
	{ file: "01-live-dispatch-map.png", path: "/", prepare: live },
	{ file: "02-decision-reasoning.png", path: "/decisions?kind=assign", prepare: decisions },
	{ file: "03-haul-plan-what-if.png", path: "/plan", prepare: plan },
	{ file: "04-payload-compliance.png", path: "/payload", prepare: payload },
	{ file: "05-policy-comparison.png", path: "/policies", prepare: policies },
];

const capture = async (browser: Browser, shot: TShot): Promise<void> => {
	const page = await browser.newPage({ viewport: VIEWPORT, deviceScaleFactor: 1 });
	try {
		await page.goto(`${BASE_URL}${shot.path}`, { waitUntil: "load" });
		await shot.prepare(page);
		await page.screenshot({ path: `${OUT_DIR}${shot.file}` });
		console.info(JSON.stringify({ event: "screenshot_saved", file: shot.file }));
	} finally {
		await page.close();
	}
};

const main = async (): Promise<void> => {
	mkdirSync(OUT_DIR, { recursive: true });
	const browser = await chromium.launch({ channel: CHANNEL, headless: true });
	try {
		for (const shot of SHOTS) {
			await capture(browser, shot);
		}
	} finally {
		await browser.close();
	}
};

await main();

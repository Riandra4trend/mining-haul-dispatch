import { readFileSync } from "node:fs";
import { join } from "node:path";
import { A, D } from "@mobily/ts-belt";
import { describe, expect, it } from "vitest";
import { AA_TEXT_CONTRAST, contrastRatio, PALETTE, TEXT_PAIRS, type TPaletteKey } from "./tokens";

const TOKENS_CSS = join(process.cwd(), "src", "styles", "tokens.css");
const css = readFileSync(TOKENS_CSS, "utf-8");

describe("Pit daylight tokens", (): void => {
	it("defines every palette colour as a CSS variable", (): void => {
		A.forEach(D.values(PALETTE), (hex: string): void => {
			expect(css.toLowerCase()).toContain(hex);
		});
	});

	it.each(TEXT_PAIRS)(
		"%s text on %s meets WCAG AA contrast",
		(foreground: TPaletteKey, background: TPaletteKey): void => {
			expect(contrastRatio(PALETTE[foreground], PALETTE[background])).toBeGreaterThanOrEqual(
				AA_TEXT_CONTRAST,
			);
		},
	);

	it("keeps muted grey off the sand background, where it would fail AA", (): void => {
		expect(contrastRatio(PALETTE.MUTED, PALETTE.SAND)).toBeLessThan(AA_TEXT_CONTRAST);
	});
});

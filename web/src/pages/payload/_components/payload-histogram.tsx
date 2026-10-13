import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { linearScale, niceDomain, tickValues } from "../../../lib/scales";
import { PAYLOAD_MESSAGE } from "../../../messages/payload/message";
import type { THistogramBin } from "../../../shared/types/reports";
import styles from "./payload.module.css";

type TPayloadHistogramProps = { bins: THistogramBin[] };

const WIDTH = 760;
const HEIGHT = 300;
const MARGIN = { top: 24, right: 16, bottom: 36, left: 44 };
const REFERENCES = [100, 110, 120];
const X_TICKS = [70, 80, 90, 100, 110, 120, 130];
const PERCENT = "%";

export const PayloadHistogram: FC<TPayloadHistogramProps> = (props): ReactElement => {
	const first = props.bins[0]?.low_pct ?? 70;
	const last = props.bins[props.bins.length - 1]?.high_pct ?? 135;
	const x = linearScale({ min: first, max: last }, { min: MARGIN.left, max: WIDTH - MARGIN.right });
	const counts = A.map(props.bins, (bin: THistogramBin): number => bin.count) as number[];
	const domain = niceDomain([...counts, 1], 4, true);
	const y = linearScale(domain, { min: HEIGHT - MARGIN.bottom, max: MARGIN.top });
	return (
		<svg
			className={styles.chart}
			viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
			role="img"
			aria-label={PAYLOAD_MESSAGE.HISTOGRAM_LABEL}
		>
			{A.map(
				tickValues(domain, 4),
				(tick: number): ReactElement => (
					<g key={tick}>
						<line
							className={styles.gridLine}
							x1={MARGIN.left}
							x2={WIDTH - MARGIN.right}
							y1={y(tick)}
							y2={y(tick)}
						/>
						<text className={styles.axis} x={MARGIN.left - 8} y={y(tick) + 4} textAnchor="end">
							{tick}
						</text>
					</g>
				),
			)}
			{A.map(
				props.bins,
				(bin: THistogramBin): ReactElement => (
					<rect
						key={bin.low_pct}
						className={styles[`bar${bin.band}`]}
						x={x(bin.low_pct) + 1}
						width={Math.max(0, x(bin.high_pct) - x(bin.low_pct) - 2)}
						y={y(bin.count)}
						height={Math.max(0, y(domain.min) - y(bin.count))}
						rx={2}
					>
						<title>{`${bin.low_pct}${PERCENT} - ${bin.high_pct}${PERCENT}: ${bin.count}`}</title>
					</rect>
				),
			)}
			{A.map(
				REFERENCES,
				(reference: number): ReactElement => (
					<g key={reference}>
						<line
							className={styles.refLine}
							x1={x(reference)}
							x2={x(reference)}
							y1={MARGIN.top - 8}
							y2={HEIGHT - MARGIN.bottom}
						/>
						<text className={styles.refLabel} x={x(reference) + 4} y={MARGIN.top - 10}>
							{reference}
							{PERCENT}
						</text>
					</g>
				),
			)}
			{A.map(
				X_TICKS,
				(tick: number): ReactElement => (
					<text
						key={tick}
						className={styles.axis}
						x={x(tick)}
						y={HEIGHT - MARGIN.bottom + 18}
						textAnchor="middle"
					>
						{tick}
						{PERCENT}
					</text>
				),
			)}
		</svg>
	);
};

import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import uiStyles from "../../../components/ui.module.css";
import { formatNumber } from "../../../lib/format";
import { linearScale, niceDomain } from "../../../lib/scales";
import { POLICY_SHORT } from "../../../messages/domain/message";
import type { TKpi } from "../../../shared/domain";
import type { TInterval, TPolicySummary } from "../../../shared/types/reports";
import styles from "./policies.module.css";

type TCiChartProps = { title: string; kpi: TKpi; summaries: TPolicySummary[] };

const WIDTH = 360;
const ROW = 34;
const LABEL_W = 132;
const VALUE_W = 64;
const TOP = 8;
const CAP = 6;
const DOT = 5;

const digitsFor = (interval: TInterval): number => (Math.abs(interval.mean) >= 100 ? 0 : 1);

export const CiChart: FC<TCiChartProps> = (props): ReactElement => {
	const intervals = A.map(props.summaries, (summary: TPolicySummary): TInterval => summary.kpis[props.kpi]);
	const values = A.flat(A.map(intervals, (i: TInterval): number[] => [i.low, i.high])) as number[];
	const domain = niceDomain(values, 3, false);
	const x = linearScale(domain, { min: LABEL_W, max: WIDTH - VALUE_W });
	const height = TOP * 2 + ROW * props.summaries.length;
	return (
		<div className={`${uiStyles.panel} ${styles.chartCard}`}>
			<h3 className={styles.chartTitle}>{props.title}</h3>
			<svg className={styles.chart} viewBox={`0 0 ${WIDTH} ${height}`} role="img" aria-label={props.title}>
				{A.mapWithIndex(props.summaries, (index: number, summary: TPolicySummary): ReactElement => {
					const interval = summary.kpis[props.kpi];
					const y = TOP + ROW * index + ROW / 2;
					return (
						<g key={summary.policy}>
							<line className={styles.axis} x1={LABEL_W} x2={WIDTH - VALUE_W} y1={y} y2={y} />
							<text className={styles.label} x={0} y={y + 4}>
								{POLICY_SHORT[summary.policy]}
							</text>
							<line className={styles.whisker} x1={x(interval.low)} x2={x(interval.high)} y1={y} y2={y} />
							<line
								className={styles.whisker}
								x1={x(interval.low)}
								x2={x(interval.low)}
								y1={y - CAP}
								y2={y + CAP}
							/>
							<line
								className={styles.whisker}
								x1={x(interval.high)}
								x2={x(interval.high)}
								y1={y - CAP}
								y2={y + CAP}
							/>
							<circle className={styles[`dot${summary.policy}`]} cx={x(interval.mean)} cy={y} r={DOT} />
							<text className={styles.value} x={WIDTH} y={y + 4} textAnchor="end">
								{formatNumber(interval.mean, digitsFor(interval))}
							</text>
						</g>
					);
				})}
			</svg>
		</div>
	);
};

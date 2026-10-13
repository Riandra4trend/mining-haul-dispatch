import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { Panel } from "../../../components/panel";
import { StatusPill } from "../../../components/status-pill";
import { TONE } from "../../../components/tone";
import { formatNumber, formatPercent, formatTonnes } from "../../../lib/format";
import { PAYLOAD_MESSAGE } from "../../../messages/payload/message";
import type { TCompliance } from "../../../shared/types/reports";
import styles from "./payload.module.css";

type TPolicyChecksProps = { overall: TCompliance; targetT: number };

type TRule = { label: string; ok: boolean; value: string };

const rules = (overall: TCompliance): TRule[] => [
	{ label: PAYLOAD_MESSAGE.RULE_MEAN, ok: overall.mean_ok, value: formatPercent(overall.mean_pct) },
	{
		label: PAYLOAD_MESSAGE.RULE_110,
		ok: overall.over_110_ok,
		value: formatPercent(overall.share_over_110_pct),
	},
	{ label: PAYLOAD_MESSAGE.RULE_120, ok: overall.over_120_ok, value: formatNumber(overall.count_over_120) },
];

export const PolicyChecks: FC<TPolicyChecksProps> = (props): ReactElement => {
	const verdict = props.overall.compliant ? (
		<StatusPill tone={TONE.FLOW} label={PAYLOAD_MESSAGE.COMPLIANT} />
	) : (
		<StatusPill tone={TONE.DANGER} label={PAYLOAD_MESSAGE.NOT_COMPLIANT} />
	);
	return (
		<Panel title={PAYLOAD_MESSAGE.POLICY} actions={verdict}>
			<ul className={styles.rules}>
				{A.map(
					rules(props.overall),
					(rule: TRule): ReactElement => (
						<li key={rule.label} className={styles.rule}>
							<span>
								{rule.label}
								<br />
								<span className={styles.ruleValue}>{rule.value}</span>
							</span>
							<StatusPill
								tone={rule.ok ? TONE.FLOW : TONE.DANGER}
								label={rule.ok ? PAYLOAD_MESSAGE.PASS : PAYLOAD_MESSAGE.FAIL}
							/>
						</li>
					),
				)}
				<li className={styles.rule}>
					<span>{PAYLOAD_MESSAGE.LOADS}</span>
					<span className="num">{formatNumber(props.overall.loads)}</span>
				</li>
				<li className={styles.rule}>
					<span>{PAYLOAD_MESSAGE.TARGET}</span>
					<span className="num">{formatTonnes(props.targetT)}</span>
				</li>
			</ul>
		</Panel>
	);
};

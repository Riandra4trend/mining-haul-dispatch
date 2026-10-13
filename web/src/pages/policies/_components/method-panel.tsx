import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { Panel } from "../../../components/panel";
import { StatusPill } from "../../../components/status-pill";
import { TONE } from "../../../components/tone";
import { formatNumber } from "../../../lib/format";
import { POLICIES_MESSAGE } from "../../../messages/policies/message";
import type { TComparisonResult } from "../../../shared/types/reports";
import styles from "./policies.module.css";

type TMethodPanelProps = { result: TComparisonResult };

const facts = (result: TComparisonResult): string[] => [
	`${formatNumber(result.replications)} ${POLICIES_MESSAGE.REPLICATIONS}`,
	`${formatNumber(result.shift_hours)} ${POLICIES_MESSAGE.HOURS}`,
	`${formatNumber(result.trucks)} ${POLICIES_MESSAGE.TRUCKS}`,
	`${POLICIES_MESSAGE.SEED} ${result.seed}`,
];

export const MethodPanel: FC<TMethodPanelProps> = (props): ReactElement => (
	<Panel title={POLICIES_MESSAGE.METHOD}>
		<div className={styles.method}>
			<p>{POLICIES_MESSAGE.METHOD_NOTE}</p>
			<div className={styles.facts}>
				{A.map(
					facts(props.result),
					(fact: string): ReactElement => (
						<StatusPill key={fact} tone={TONE.NEUTRAL} dot={false} label={fact} />
					),
				)}
			</div>
			<p>{props.result.note}</p>
			<p>{POLICIES_MESSAGE.HONEST}</p>
		</div>
	</Panel>
);

import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { Panel } from "../../../components/panel";
import { formatNumber, formatPercent } from "../../../lib/format";
import { SENSORS_MESSAGE } from "../../../messages/sensors/message";
import type { TCongestionThresholds } from "../../../shared/types/sensors";
import styles from "./sensors.module.css";

type TAlertRulesProps = { thresholds: TCongestionThresholds };

const PERCENT_SCALE = 100;

export const alertRules = (thresholds: TCongestionThresholds): string[] => [
	SENSORS_MESSAGE.RULE_SERVICE,
	`${SENSORS_MESSAGE.RULE_WATCH} ${formatPercent(thresholds.watch_ratio * PERCENT_SCALE, 0)} ${SENSORS_MESSAGE.RULE_WATCH_TAIL}`,
	`${SENSORS_MESSAGE.RULE_JAM} ${formatPercent(thresholds.jam_ratio * PERCENT_SCALE, 0)}, ${SENSORS_MESSAGE.RULE_JAM_CAMERA} ${formatNumber(thresholds.queue_confirm)} ${SENSORS_MESSAGE.RULE_JAM_TAIL}`,
	SENSORS_MESSAGE.RULE_HOLD,
];

export const AlertRules: FC<TAlertRulesProps> = (props): ReactElement => (
	<Panel title={SENSORS_MESSAGE.RULES_TITLE}>
		<ul className={styles.rules}>
			{A.map(
				alertRules(props.thresholds),
				(rule: string): ReactElement => (
					<li key={rule}>{rule}</li>
				),
			)}
		</ul>
		<p className={styles.note}>{SENSORS_MESSAGE.ADAPTER_NOTE}</p>
	</Panel>
);

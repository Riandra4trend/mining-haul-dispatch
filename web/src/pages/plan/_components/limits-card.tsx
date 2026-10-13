import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { Panel } from "../../../components/panel";
import { StatusPill } from "../../../components/status-pill";
import { TONE } from "../../../components/tone";
import { formatNumber, formatTph } from "../../../lib/format";
import { PLAN_MESSAGE } from "../../../messages/plan/message";
import type { TPlan } from "../../../shared/types/reports";
import styles from "./plan.module.css";

type TLimitsCardProps = { plan: TPlan };

export const LimitsCard: FC<TLimitsCardProps> = (props): ReactElement => {
	const plan = props.plan;
	const pill = plan.truck_bound ? (
		<StatusPill tone={TONE.PRIMARY} label={PLAN_MESSAGE.TRUCK_BOUND} />
	) : (
		<StatusPill tone={TONE.FLOW} label={PLAN_MESSAGE.DIG_BOUND} />
	);
	return (
		<Panel title={PLAN_MESSAGE.LIMITS} actions={pill}>
			<dl className={styles.stats}>
				<div>
					<dt>{PLAN_MESSAGE.TOTAL}</dt>
					<dd>{formatTph(plan.total_tph)}</dd>
				</div>
				<div>
					<dt>{PLAN_MESSAGE.REQUIRED}</dt>
					<dd>
						{formatNumber(plan.trucks_required, 1)} / {formatNumber(plan.trucks_effective, 1)}
					</dd>
				</div>
				<div>
					<dt>{PLAN_MESSAGE.MARGINAL}</dt>
					<dd>{plan.marginal_truck_tph === null ? formatTph(null) : formatTph(plan.marginal_truck_tph)}</dd>
				</div>
			</dl>
			<ul className={styles.notes}>
				{A.map(
					plan.notes,
					(note: string): ReactElement => (
						<li key={note}>{note}</li>
					),
				)}
			</ul>
		</Panel>
	);
};

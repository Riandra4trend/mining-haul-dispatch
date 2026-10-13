import { A } from "@mobily/ts-belt";
import type { ChangeEvent, FC, ReactElement } from "react";
import { formatNumber } from "../../../lib/format";
import { DECISIONS_MESSAGE } from "../../../messages/decisions/message";
import { DECISION_KIND_LABEL } from "../../../messages/domain/message";
import { DECISION_KIND, type TDecisionKind } from "../../../shared/domain";
import type { TDecisionList } from "../../../shared/types/reports";
import type { TDecisionFilters, TTruckOption } from "../_hooks/use-decisions";
import styles from "./decisions.module.css";

type TDecisionFiltersProps = {
	filters: TDecisionFilters;
	trucks: readonly TTruckOption[];
	list: TDecisionList | undefined;
	onKind: (kind: TDecisionKind | null) => void;
	onTruck: (truck: string | null) => void;
};

const ALL = "";
const KIND_OPTIONS: TDecisionKind[] = [DECISION_KIND.ASSIGN, DECISION_KIND.ROUTE, DECISION_KIND.REFUEL];

export const DecisionFilters: FC<TDecisionFiltersProps> = (props): ReactElement => (
	<div className={styles.filters}>
		<select
			className={styles.select}
			aria-label={DECISIONS_MESSAGE.FILTER_KIND}
			value={props.filters.kind ?? ALL}
			onChange={(event: ChangeEvent<HTMLSelectElement>): void =>
				props.onKind(event.target.value === ALL ? null : (event.target.value as TDecisionKind))
			}
		>
			<option value={ALL}>{DECISIONS_MESSAGE.ALL_KINDS}</option>
			{A.map(
				KIND_OPTIONS,
				(kind: TDecisionKind): ReactElement => (
					<option key={kind} value={kind}>
						{DECISION_KIND_LABEL[kind]}
					</option>
				),
			)}
		</select>
		<select
			className={styles.select}
			aria-label={DECISIONS_MESSAGE.FILTER_TRUCK}
			value={props.filters.truck ?? ALL}
			onChange={(event: ChangeEvent<HTMLSelectElement>): void =>
				props.onTruck(event.target.value === ALL ? null : event.target.value)
			}
		>
			<option value={ALL}>{DECISIONS_MESSAGE.ALL_TRUCKS}</option>
			{A.map(
				props.trucks,
				(truck: TTruckOption): ReactElement => (
					<option key={truck.id} value={truck.id}>
						{truck.label}
					</option>
				),
			)}
		</select>
		{props.list ? (
			<span className={styles.count}>
				{DECISIONS_MESSAGE.SHOWING} {formatNumber(props.list.items.length)} {DECISIONS_MESSAGE.OF}{" "}
				{formatNumber(props.list.total)}
			</span>
		) : null}
	</div>
);

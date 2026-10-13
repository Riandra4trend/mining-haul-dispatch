import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { KPI_LABEL } from "../../../messages/kpi/message";
import { POLICIES_MESSAGE } from "../../../messages/policies/message";
import { KPI, type TKpi } from "../../../shared/domain";
import type { TComparisonResult, TDifference } from "../../../shared/types/reports";
import { CiChart } from "./ci-chart";
import { DifferenceTable } from "./difference-table";
import { MethodPanel } from "./method-panel";
import styles from "./policies.module.css";

type TComparisonResultsProps = { result: TComparisonResult; ablation: TComparisonResult | null };

const CHART_KPIS: TKpi[] = [
	KPI.TONNES_PER_HOUR,
	KPI.EXCAVATOR_IDLE_PCT,
	KPI.QUEUE_MIN_PER_TRUCK,
	KPI.FUEL_BAY_WAIT_MIN,
	KPI.LOADED_RAMP_STOPS,
	KPI.PAYLOAD_OVER_110_PCT,
];

const ABLATION_KPIS: readonly TKpi[] = [KPI.TONNES_PER_HOUR, KPI.FUEL_BAY_WAIT_MIN, KPI.LOADED_RAMP_STOPS];

export const ablationRows = (ablation: TComparisonResult): readonly TDifference[] =>
	A.filter(ablation.differences, (difference: TDifference): boolean =>
		A.includes(ABLATION_KPIS, difference.kpi),
	);

export const ComparisonResults: FC<TComparisonResultsProps> = (props): ReactElement => (
	<>
		<MethodPanel result={props.result} />
		<div className={styles.charts}>
			{A.map(
				CHART_KPIS,
				(kpi: TKpi): ReactElement => (
					<CiChart key={kpi} title={KPI_LABEL[kpi]} kpi={kpi} summaries={props.result.policies} />
				),
			)}
		</div>
		<DifferenceTable title={POLICIES_MESSAGE.DIFFERENCES} differences={props.result.differences} />
		{props.ablation ? (
			<DifferenceTable
				title={POLICIES_MESSAGE.ABLATION}
				note={POLICIES_MESSAGE.ABLATION_NOTE}
				differences={ablationRows(props.ablation)}
			/>
		) : null}
	</>
);

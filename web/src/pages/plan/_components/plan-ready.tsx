import type { FC, ReactElement } from "react";
import { Panel } from "../../../components/panel";
import { PitMap } from "../../../components/pit-map/pit-map";
import { StatusPill } from "../../../components/status-pill";
import { TONE } from "../../../components/tone";
import { clockTime } from "../../../lib/format";
import { PLAN_MESSAGE } from "../../../messages/plan/message";
import type { TPlanData, TWhatIf } from "../_hooks/use-plan";
import { BlendCard } from "./blend-card";
import { LimitsCard } from "./limits-card";
import styles from "./plan.module.css";
import { RouteTable } from "./route-table";
import { WhatIfCard } from "./what-if-card";

type TPlanReadyProps = { data: TPlanData; whatIf: TWhatIf };

export const PlanReady: FC<TPlanReadyProps> = (props): ReactElement => {
	const plan = props.data.plan;
	const network = props.data.network;
	const since = (
		<StatusPill
			tone={TONE.NEUTRAL}
			dot={false}
			label={`${PLAN_MESSAGE.SINCE} ${clockTime(network.shift.start_minute, plan.since_min)}`}
		/>
	);
	return (
		<div className={styles.grid}>
			<div className={styles.left}>
				<Panel title={PLAN_MESSAGE.FLOW_MAP} actions={since} flush>
					<div className={styles.mapBox}>
						<PitMap network={network} label={PLAN_MESSAGE.FLOW_LABEL} roadFlows={plan.road_flows} />
					</div>
				</Panel>
				<RouteTable routes={plan.routes} />
			</div>
			<div className={styles.side}>
				<WhatIfCard
					excavators={network.excavators}
					input={props.whatIf.input}
					result={props.whatIf.mutation.data}
					pending={props.whatIf.mutation.isPending}
					error={props.whatIf.mutation.error}
					onTrucks={props.whatIf.setTrucks}
					onToggle={props.whatIf.toggleDown}
					onRun={props.whatIf.run}
				/>
				<LimitsCard plan={plan} />
				<BlendCard blend={plan.blend} band={network.quality_band} />
			</div>
		</div>
	);
};

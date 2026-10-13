import type { FC, ReactElement } from "react";
import { Panel } from "../../../components/panel";
import { EmptyState } from "../../../components/states";
import { PAYLOAD_MESSAGE } from "../../../messages/payload/message";
import type { TPayloadReady } from "../_hooks/use-payload";
import { BandLegend } from "./band-legend";
import styles from "./payload.module.css";
import { PayloadHistogram } from "./payload-histogram";
import { PayloadTables } from "./payload-tables";
import { PolicyChecks } from "./policy-checks";
import { TicketList } from "./ticket-list";

type TPayloadReadyProps = { ready: TPayloadReady };

export const PayloadReady: FC<TPayloadReadyProps> = (props): ReactElement => {
	const report = props.ready.report;
	return (
		<>
			<div className={styles.grid}>
				<Panel title={PAYLOAD_MESSAGE.HISTOGRAM}>
					{report.overall.loads === 0 ? (
						<EmptyState title={PAYLOAD_MESSAGE.EMPTY} />
					) : (
						<>
							<PayloadHistogram bins={report.histogram} />
							<BandLegend />
						</>
					)}
				</Panel>
				<PolicyChecks overall={report.overall} targetT={report.target_t} />
			</div>
			<div className={styles.lower}>
				<PayloadTables byExcavator={report.by_excavator} reconciliation={report.reconciliation} />
			</div>
			<TicketList
				tickets={report.recent_tickets}
				targetT={report.target_t}
				shiftStartMinute={props.ready.shiftStartMinute}
			/>
		</>
	);
};

import type { FC, ReactElement } from "react";
import { StatusPill } from "../../../components/status-pill";
import { TableScroll } from "../../../components/table-scroll";
import { TONE } from "../../../components/tone";
import { kindTone } from "../../../lib/decision-tone";
import { clockTime, formatNumber, formatPercent } from "../../../lib/format";
import { APP_MESSAGE } from "../../../messages/app/message";
import { DECISIONS_MESSAGE } from "../../../messages/decisions/message";
import { DECISION_KIND_LABEL, DECISION_METHOD_LABEL } from "../../../messages/domain/message";
import type { TDecisionDetail } from "../../../shared/types/reports";
import { CandidateTable } from "./candidate-table";
import styles from "./decisions.module.css";

type TDecisionReasoningProps = { detail: TDecisionDetail; shiftStartMinute: number };

const NONE = "";

export const DecisionReasoning: FC<TDecisionReasoningProps> = (props): ReactElement => {
	const detail = props.detail;
	return (
		<div className={styles.detailBody}>
			<div className={styles.meta}>
				<StatusPill
					tone={TONE.NEUTRAL}
					dot={false}
					label={`${DECISIONS_MESSAGE.AT} ${clockTime(props.shiftStartMinute, detail.time_min)}`}
				/>
				<StatusPill tone={TONE.NEUTRAL} dot={false} label={`${DECISIONS_MESSAGE.TRUCK} ${detail.truck_id}`} />
				<StatusPill tone={kindTone(detail.kind)} label={DECISION_KIND_LABEL[detail.kind]} />
				<StatusPill tone={TONE.FLOW} dot={false} label={DECISION_METHOD_LABEL[detail.method]} />
			</div>
			<p className={styles.reason}>{detail.reason}</p>
			{detail.candidates.length > 0 ? (
				<div>
					<h3 className={styles.subhead}>{DECISIONS_MESSAGE.CANDIDATES}</h3>
					<TableScroll>
						<CandidateTable candidates={detail.candidates} chosen={detail.target} kind={detail.kind} />
					</TableScroll>
					<p className={styles.note}>{DECISIONS_MESSAGE.SCORE_NOTE}</p>
				</div>
			) : null}
			<p className={styles.note}>
				{DECISIONS_MESSAGE.FUEL_AT} {formatPercent(detail.fuel_pct, 0)}
				{detail.batch_size > 1
					? `${APP_MESSAGE.SEPARATOR}${DECISIONS_MESSAGE.BATCH} ${formatNumber(detail.batch_size - 1)}`
					: NONE}
			</p>
		</div>
	);
};

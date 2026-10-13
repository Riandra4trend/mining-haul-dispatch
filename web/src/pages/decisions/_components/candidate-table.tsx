import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { match } from "ts-pattern";
import { formatMinutes, formatNumber, formatSigned } from "../../../lib/format";
import { DECISIONS_MESSAGE } from "../../../messages/decisions/message";
import { DECISION_KIND, type TDecisionKind } from "../../../shared/domain";
import type { TCandidate } from "../../../shared/types/reports";
import styles from "./decisions.module.css";

type TCandidateTableProps = { candidates: TCandidate[]; chosen: string | null; kind: TDecisionKind };

const NONE = "";

const candidateLabel = (kind: TDecisionKind): string =>
	match(kind)
		.with(DECISION_KIND.ROUTE, (): string => DECISIONS_MESSAGE.DESTINATION)
		.with(
			DECISION_KIND.ASSIGN,
			DECISION_KIND.REFUEL,
			DECISION_KIND.WAIT,
			(): string => DECISIONS_MESSAGE.CANDIDATE,
		)
		.exhaustive();

const renderCandidate = (candidate: TCandidate, chosen: string | null): ReactElement => (
	<tr key={candidate.target} className={candidate.target === chosen ? styles.chosen : NONE}>
		<td className={styles.mono}>{candidate.target}</td>
		<td className={`${styles.mono} ${styles.right}`}>{formatSigned(candidate.behind_min)}</td>
		<td className={`${styles.mono} ${styles.right}`}>{formatMinutes(candidate.travel_min)}</td>
		<td className={`${styles.mono} ${styles.right}`}>{formatMinutes(candidate.queue_min)}</td>
		<td className={`${styles.mono} ${styles.right}`}>{formatSigned(candidate.score)}</td>
		<td className={`${styles.mono} ${styles.right}`}>{formatNumber(candidate.rate_tph)}</td>
	</tr>
);

export const CandidateTable: FC<TCandidateTableProps> = (props): ReactElement => (
	<table className={styles.table}>
		<thead>
			<tr>
				<th>{candidateLabel(props.kind)}</th>
				<th className={styles.right}>{DECISIONS_MESSAGE.BEHIND}</th>
				<th className={styles.right}>{DECISIONS_MESSAGE.TRAVEL}</th>
				<th className={styles.right}>{DECISIONS_MESSAGE.QUEUE}</th>
				<th className={styles.right}>{DECISIONS_MESSAGE.SCORE}</th>
				<th className={styles.right}>{DECISIONS_MESSAGE.RATE}</th>
			</tr>
		</thead>
		<tbody>
			{A.map(
				props.candidates,
				(candidate: TCandidate): ReactElement => renderCandidate(candidate, props.chosen),
			)}
		</tbody>
	</table>
);

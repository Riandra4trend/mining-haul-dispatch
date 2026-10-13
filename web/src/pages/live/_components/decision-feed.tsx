import { A } from "@mobily/ts-belt";
import { type FC, type ReactElement, useState } from "react";
import { Link } from "react-router-dom";
import { Panel } from "../../../components/panel";
import { EmptyState } from "../../../components/states";
import { StatusPill } from "../../../components/status-pill";
import { kindTone } from "../../../lib/decision-tone";
import { clockTime } from "../../../lib/format";
import { DECISION_KIND_LABEL } from "../../../messages/domain/message";
import { LIVE_MESSAGE } from "../../../messages/live/message";
import { decisionLink, ROUTE } from "../../../shared/paths";
import type { TDecisionSummary } from "../../../shared/types/live";
import styles from "./live.module.css";

type TDecisionFeedProps = { decisions: TDecisionSummary[]; shiftStartMinute: number };

const ARROW = "→";

export const DecisionFeed: FC<TDecisionFeedProps> = (props): ReactElement => {
	const [open, setOpen] = useState<number | null>(null);
	const action = (
		<Link className={styles.link} to={ROUTE.DECISIONS}>
			{LIVE_MESSAGE.FEED_ALL}
		</Link>
	);
	return (
		<Panel title={LIVE_MESSAGE.FEED_TITLE} actions={action} flush>
			{A.isEmpty(props.decisions) ? (
				<EmptyState title={LIVE_MESSAGE.FEED_EMPTY} />
			) : (
				<ul className={styles.feed}>
					{A.map(
						props.decisions,
						(decision: TDecisionSummary): ReactElement => (
							<li key={decision.id} className={styles.feedItem}>
								<button
									type="button"
									className={styles.feedButton}
									aria-expanded={open === decision.id}
									onClick={(): void => setOpen(open === decision.id ? null : decision.id)}
								>
									<span className={styles.time}>{clockTime(props.shiftStartMinute, decision.time_min)}</span>
									<span className={styles.truckId}>{decision.truck_id}</span>
									<span className={styles.summary}>
										<StatusPill
											tone={kindTone(decision.kind)}
											dot={false}
											label={DECISION_KIND_LABEL[decision.kind]}
										/>{" "}
										{ARROW} <strong>{decision.target}</strong>
									</span>
								</button>
								{open === decision.id ? (
									<div className={styles.reason}>
										<p>{decision.reason}</p>
										<Link className={styles.link} to={decisionLink(decision.id)}>
											{LIVE_MESSAGE.OPEN_DETAIL}
										</Link>
									</div>
								) : null}
							</li>
						),
					)}
				</ul>
			)}
		</Panel>
	);
};

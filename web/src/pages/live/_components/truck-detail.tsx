import type { CSSProperties, FC, ReactElement } from "react";
import { Link } from "react-router-dom";
import { match, P } from "ts-pattern";
import { Panel } from "../../../components/panel";
import { StatusPill } from "../../../components/status-pill";
import { TONE } from "../../../components/tone";
import { formatPercent, NOT_SET } from "../../../lib/format";
import { ACTIVITY_LABEL } from "../../../messages/domain/message";
import { LIVE_MESSAGE } from "../../../messages/live/message";
import { decisionLink } from "../../../shared/paths";
import type { TTruck } from "../../../shared/types/live";
import type { TTruckDecision } from "../_hooks/use-live-page";
import styles from "./card.module.css";

type TTruckDetailProps = { truck: TTruck; decision: TTruckDecision; onClose: () => void };

const LOW_FUEL_PCT = 25;

const lastDecision = (truck: TTruck, decision: TTruckDecision): ReactElement =>
	match({ id: truck.last_decision_id, detail: decision.detail, pending: decision.pending })
		.with({ id: P.nullish }, (): ReactElement => <p className={styles.hint}>{LIVE_MESSAGE.DECISION_NONE}</p>)
		.with(
			{ id: P.number, detail: P.nonNullable },
			(found): ReactElement => (
				<>
					<p className={styles.reason}>{found.detail.reason}</p>
					<Link className={styles.link} to={decisionLink(found.id)}>
						{LIVE_MESSAGE.OPEN_DETAIL}
					</Link>
				</>
			),
		)
		.with(
			{ pending: true },
			(): ReactElement => <p className={styles.hint}>{LIVE_MESSAGE.DECISION_LOADING}</p>,
		)
		.otherwise((): ReactElement => <p className={styles.hint}>{NOT_SET}</p>);

export const TruckDetail: FC<TTruckDetailProps> = (props): ReactElement => {
	const truck = props.truck;
	const fuel: CSSProperties = { width: `${truck.fuel_pct}%` };
	const close = (
		<button type="button" className={styles.link} onClick={props.onClose}>
			{LIVE_MESSAGE.CLOSE}
		</button>
	);
	return (
		<Panel title={`${LIVE_MESSAGE.TRUCK_TITLE} ${truck.id}`} actions={close}>
			<div className={styles.body}>
				<dl className={styles.facts}>
					<div>
						<dt>{LIVE_MESSAGE.OPERATOR}</dt>
						<dd>{truck.operator_name ?? NOT_SET}</dd>
					</div>
					<div>
						<dt>{LIVE_MESSAGE.ACTIVITY}</dt>
						<dd>
							<StatusPill tone={TONE.NEUTRAL} label={ACTIVITY_LABEL[truck.activity]} />
						</dd>
					</div>
					<div>
						<dt>{LIVE_MESSAGE.HEADING_TO}</dt>
						<dd className={styles.value}>{truck.target ?? NOT_SET}</dd>
					</div>
					<div>
						<dt>{LIVE_MESSAGE.FUEL}</dt>
						<dd className={styles.value}>{formatPercent(truck.fuel_pct, 0)}</dd>
					</div>
				</dl>
				<div className={styles.fuelTrack}>
					<div
						className={`${styles.fuelFill} ${truck.fuel_pct < LOW_FUEL_PCT ? styles.fuelLow : ""}`}
						style={fuel}
					/>
				</div>
				<div>
					<span className={styles.reasonLabel}>{LIVE_MESSAGE.LAST_DECISION}</span>
					{lastDecision(truck, props.decision)}
				</div>
			</div>
		</Panel>
	);
};

import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { match } from "ts-pattern";
import { Panel } from "../../../components/panel";
import { EmptyState } from "../../../components/states";
import { StatusPill } from "../../../components/status-pill";
import { TONE, type TTone } from "../../../components/tone";
import { formatNumber } from "../../../lib/format";
import { APP_MESSAGE } from "../../../messages/app/message";
import { CONGESTION_LEVEL_LABEL } from "../../../messages/domain/message";
import { SENSORS_MESSAGE } from "../../../messages/sensors/message";
import { CONGESTION_LEVEL, type TCongestionLevel } from "../../../shared/domain";
import type { TCongestionAlert } from "../../../shared/types/sensors";
import styles from "./sensors.module.css";

type TAlertListProps = { alerts: TCongestionAlert[] };

export const levelTone = (level: TCongestionLevel): TTone =>
	match(level)
		.with(CONGESTION_LEVEL.WATCH, (): TTone => TONE.WARNING)
		.with(CONGESTION_LEVEL.CONGESTED, (): TTone => TONE.DANGER)
		.exhaustive();

const speedText = (alert: TCongestionAlert): string =>
	`${SENSORS_MESSAGE.SPEED} ${formatNumber(alert.mean_speed_kmh, 1)} ${SENSORS_MESSAGE.KMH}, ${SENSORS_MESSAGE.FREE} ${formatNumber(alert.free_speed_kmh, 1)} ${SENSORS_MESSAGE.KMH}`;

const trucksText = (alert: TCongestionAlert): string =>
	`${formatNumber(alert.trucks)} ${SENSORS_MESSAGE.TRUCKS}, ${formatNumber(alert.stopped_trucks)} ${SENSORS_MESSAGE.STOPPED}`;

const cameraText = (alert: TCongestionAlert): string =>
	alert.camera_id === null
		? SENSORS_MESSAGE.NO_CAMERA
		: `${alert.camera_id} ${SENSORS_MESSAGE.CAMERA_CONFIRMS} ${formatNumber(alert.queue_trucks)}`;

const renderAlert = (alert: TCongestionAlert): ReactElement => (
	<li key={alert.road_id} className={styles.alert}>
		<div className={styles.alertHead}>
			<StatusPill tone={levelTone(alert.level)} label={CONGESTION_LEVEL_LABEL[alert.level]} />
			<span className={styles.road}>{alert.road_id}</span>
			<span className={styles.roadName}>{alert.road_name}</span>
		</div>
		<p className={styles.evidence}>
			{speedText(alert)}
			{APP_MESSAGE.SEPARATOR}
			{trucksText(alert)}
			{APP_MESSAGE.SEPARATOR}
			{cameraText(alert)}
		</p>
	</li>
);

export const AlertList: FC<TAlertListProps> = (props): ReactElement => (
	<Panel title={SENSORS_MESSAGE.ALERTS_TITLE} flush>
		{A.isEmpty(props.alerts) ? (
			<EmptyState title={SENSORS_MESSAGE.NO_ALERTS} hint={SENSORS_MESSAGE.NO_ALERTS_HINT} />
		) : (
			<ul className={styles.alerts}>{A.map(props.alerts, renderAlert)}</ul>
		)}
	</Panel>
);

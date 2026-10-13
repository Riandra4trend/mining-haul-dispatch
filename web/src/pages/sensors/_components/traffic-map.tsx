import type { FC, ReactElement } from "react";
import { Panel } from "../../../components/panel";
import legendStyles from "../../../components/pit-map/legend.module.css";
import { PitMap } from "../../../components/pit-map/pit-map";
import { StatusPill } from "../../../components/status-pill";
import { TONE } from "../../../components/tone";
import { formatNumber } from "../../../lib/format";
import { CONGESTION_LEVEL_LABEL } from "../../../messages/domain/message";
import { LIVE_MESSAGE } from "../../../messages/live/message";
import { SENSORS_MESSAGE } from "../../../messages/sensors/message";
import { CONGESTION_LEVEL } from "../../../shared/domain";
import type { TSensorsReady } from "../_hooks/use-sensors";
import styles from "./sensors.module.css";

type TTrafficMapProps = { ready: TSensorsReady };

export const TrafficMap: FC<TTrafficMapProps> = (props): ReactElement => {
	const windowPill = (
		<StatusPill
			tone={TONE.NEUTRAL}
			dot={false}
			label={`${SENSORS_MESSAGE.WINDOW} ${formatNumber(props.ready.report.window_min)} ${SENSORS_MESSAGE.MINUTES}`}
		/>
	);
	return (
		<Panel title={SENSORS_MESSAGE.MAP_TITLE} actions={windowPill} flush>
			<div className={styles.mapBox}>
				<PitMap
					network={props.ready.network}
					label={SENSORS_MESSAGE.MAP_LABEL}
					congestion={props.ready.congestion}
					fixes={props.ready.report.gps.latest}
				/>
			</div>
			<ul className={legendStyles.legend} aria-label={LIVE_MESSAGE.LEGEND}>
				<li className={legendStyles.item}>
					<span className={legendStyles.fix} aria-hidden="true" />
					{SENSORS_MESSAGE.FIX_TITLE}
				</li>
				<li className={legendStyles.item}>
					<span className={legendStyles.fixHolding} aria-hidden="true" />
					{SENSORS_MESSAGE.HOLDING_FIX}
				</li>
				<li className={legendStyles.item}>
					<span className={legendStyles.fixServed} aria-hidden="true" />
					{SENSORS_MESSAGE.SERVED_FIX}
				</li>
				<li className={legendStyles.item}>
					<span className={legendStyles.watch} aria-hidden="true" />
					{CONGESTION_LEVEL_LABEL[CONGESTION_LEVEL.WATCH]}
				</li>
				<li className={legendStyles.item}>
					<span className={legendStyles.jam} aria-hidden="true" />
					{CONGESTION_LEVEL_LABEL[CONGESTION_LEVEL.CONGESTED]}
				</li>
				<li className={legendStyles.item}>
					<span className={legendStyles.lane} aria-hidden="true" />
					{LIVE_MESSAGE.SINGLE_LANE}
				</li>
			</ul>
		</Panel>
	);
};

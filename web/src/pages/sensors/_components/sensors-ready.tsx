import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { KpiTile } from "../../../components/kpi-tile";
import type { TSensorsReady } from "../_hooks/use-sensors";
import { feedTiles, type TFeedTile } from "../_utils/feed-tiles";
import { AlertList } from "./alert-list";
import { AlertRules } from "./alert-rules";
import { CameraTable, FuelTable } from "./feed-tables";
import styles from "./sensors.module.css";
import { TicketTable } from "./ticket-table";
import { TrafficMap } from "./traffic-map";

type TSensorsReadyProps = { ready: TSensorsReady };

export const SensorsReady: FC<TSensorsReadyProps> = (props): ReactElement => {
	const report = props.ready.report;
	return (
		<>
			<div className={styles.tiles}>
				{A.map(
					feedTiles(report),
					(tile: TFeedTile): ReactElement => (
						<KpiTile key={tile.key} label={tile.label} value={tile.value} foot={tile.foot} tone={tile.tone} />
					),
				)}
			</div>
			<div className={styles.grid}>
				<TrafficMap ready={props.ready} />
				<div className={styles.side}>
					<AlertList alerts={report.congestion} />
					<AlertRules thresholds={report.thresholds} />
				</div>
			</div>
			<div className={styles.tables}>
				<CameraTable cameras={report.cctv} />
				<FuelTable readings={report.fuel.readings} lowPct={report.fuel.low_threshold_pct} />
				<TicketTable
					tickets={report.weighbridge.latest}
					shiftStartMinute={props.ready.network.shift.start_minute}
				/>
			</div>
		</>
	);
};

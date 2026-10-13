import type { FC, ReactElement } from "react";
import { Panel } from "../../../components/panel";
import { MapLegend } from "../../../components/pit-map/map-legend";
import { PitMap } from "../../../components/pit-map/pit-map";
import { LIVE_MESSAGE } from "../../../messages/live/message";
import type { TLiveReady } from "../_hooks/use-live-page";
import { DecisionFeed } from "./decision-feed";
import { ExcavatorBoard } from "./excavator-board";
import { KpiStrip } from "./kpi-strip";
import styles from "./live.module.css";
import { TruckCard } from "./truck-card";

type TLiveReadyProps = { ready: TLiveReady };

export const LiveReady: FC<TLiveReadyProps> = (props): ReactElement => {
	const ready = props.ready;
	const state = ready.state;
	return (
		<>
			<KpiStrip state={state} band={ready.network.quality_band} series={ready.series} />
			<div className={styles.grid}>
				<Panel title={LIVE_MESSAGE.MAP_TITLE} flush>
					<div className={styles.mapBox}>
						<PitMap
							network={ready.network}
							label={LIVE_MESSAGE.MAP_LABEL}
							trucks={state.trucks}
							excavators={state.excavators}
							ramps={state.ramps}
							fuelQueue={state.fuel_bay.queue}
							selectedTruck={ready.selectedTruck?.id ?? null}
							onSelectTruck={ready.selectTruck}
						/>
					</div>
					<MapLegend />
				</Panel>
				<div className={styles.side}>
					<TruckCard
						state={state}
						truck={ready.selectedTruck}
						decision={ready.decision}
						onClose={(): void => ready.selectTruck(null)}
					/>
					<DecisionFeed decisions={state.recent_decisions} shiftStartMinute={state.shift_start_minute} />
				</div>
			</div>
			<ExcavatorBoard excavators={state.excavators} />
		</>
	);
};

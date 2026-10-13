import type { FC, ReactElement } from "react";
import { viewBox } from "../../lib/geometry";
import type { TCongestionLevel } from "../../shared/domain";
import type { TExcavatorLive, TRampOccupant, TTruck } from "../../shared/types/live";
import type { TNetwork } from "../../shared/types/network";
import type { TGpsFix } from "../../shared/types/sensors";
import styles from "./map.module.css";
import { MapFixes } from "./map-fixes";
import { MapGround } from "./map-ground";
import { MapOverlays } from "./map-overlays";
import { MapSites, SITE_LAYER } from "./map-sites";
import { MapTrucks } from "./map-trucks";

type TPitMapProps = {
	network: TNetwork;
	label: string;
	trucks?: TTruck[];
	excavators?: TExcavatorLive[] | null;
	ramps?: TRampOccupant[];
	fuelQueue?: number;
	roadFlows?: Record<string, number>;
	congestion?: Record<string, TCongestionLevel>;
	fixes?: TGpsFix[];
	selectedTruck?: string | null;
	onSelectTruck?: (id: string) => void;
};

const NO_OP = (): void => undefined;

export const PitMap: FC<TPitMapProps> = (props): ReactElement => (
	<svg className={styles.map} viewBox={viewBox(props.network.bounds)} role="img" aria-label={props.label}>
		<MapGround network={props.network} />
		<MapOverlays
			network={props.network}
			ramps={props.ramps ?? []}
			roadFlows={props.roadFlows}
			congestion={props.congestion}
		/>
		<MapSites
			network={props.network}
			excavators={props.excavators ?? null}
			fuelQueue={props.fuelQueue ?? 0}
			layer={SITE_LAYER.MARKERS}
		/>
		{props.trucks ? (
			<MapTrucks
				trucks={props.trucks}
				selected={props.selectedTruck ?? null}
				onSelect={props.onSelectTruck ?? NO_OP}
			/>
		) : null}
		{props.fixes ? <MapFixes fixes={props.fixes} /> : null}
		<MapSites
			network={props.network}
			excavators={props.excavators ?? null}
			fuelQueue={props.fuelQueue ?? 0}
			layer={SITE_LAYER.LABELS}
		/>
	</svg>
);

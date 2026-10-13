import type { FC, ReactElement } from "react";
import type { TLiveState, TTruck } from "../../../shared/types/live";
import type { TTruckDecision } from "../_hooks/use-live-page";
import { FleetCard } from "./fleet-card";
import { TruckDetail } from "./truck-detail";

type TTruckCardProps = {
	state: TLiveState;
	truck: TTruck | null;
	decision: TTruckDecision;
	onClose: () => void;
};

export const TruckCard: FC<TTruckCardProps> = (props): ReactElement =>
	props.truck === null ? (
		<FleetCard state={props.state} />
	) : (
		<TruckDetail truck={props.truck} decision={props.decision} onClose={props.onClose} />
	);

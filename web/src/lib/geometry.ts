import { A } from "@mobily/ts-belt";
import { match, P } from "ts-pattern";
import { ACTIVITY, type TActivity, TRUCK_STATE, type TTruckState } from "../shared/domain";
import type { TBounds, TNode, TPoint } from "../shared/types/network";

export const viewBox = (bounds: TBounds): string =>
	A.join([bounds.min_x, bounds.min_y, bounds.max_x - bounds.min_x, bounds.max_y - bounds.min_y], " ");

export type TPath = readonly TPoint[];

export const pointsAttribute = (points: TPath): string =>
	A.join(
		A.map(points, (point: TPoint): string => `${point[0]},${point[1]}`),
		" ",
	);

export const pathData = (points: TPath): string =>
	A.join(
		A.mapWithIndex(
			points,
			(index: number, point: TPoint): string => `${index === 0 ? "M" : "L"}${point[0]} ${point[1]}`,
		),
		" ",
	);

export const midpoint = (points: TPath): TPoint => {
	const middle = points[Math.floor((points.length - 1) / 2)] ?? [0, 0];
	const next = points[Math.floor((points.length - 1) / 2) + 1] ?? middle;
	return [(middle[0] + next[0]) / 2, (middle[1] + next[1]) / 2];
};

export const centroid = (points: TPath): TPoint => {
	const count = Math.max(points.length, 1);
	const x = A.reduce(points, 0, (sum: number, point: TPoint): number => sum + point[0]) / count;
	const y = A.reduce(points, 0, (sum: number, point: TPoint): number => sum + point[1]) / count;
	return [x, y];
};

export const nodeById = (nodes: TNode[], id: string): TNode | undefined =>
	A.find(nodes, (node: TNode): boolean => node.id === id) ?? undefined;

export const truckState = (activity: TActivity): TTruckState =>
	match(activity)
		.with(ACTIVITY.TRAVEL_LOADED, (): TTruckState => TRUCK_STATE.LOADED)
		.with(ACTIVITY.TRAVEL_EMPTY, (): TTruckState => TRUCK_STATE.EMPTY)
		.with(
			P.union(
				ACTIVITY.QUEUE_LOAD,
				ACTIVITY.QUEUE_DUMP,
				ACTIVITY.QUEUE_FUEL,
				ACTIVITY.RAMP_WAIT,
				ACTIVITY.WAITING,
			),
			(): TTruckState => TRUCK_STATE.WAITING,
		)
		.with(
			P.union(ACTIVITY.LOADING, ACTIVITY.DUMPING, ACTIVITY.FUELLING),
			(): TTruckState => TRUCK_STATE.SERVICE,
		)
		.with(ACTIVITY.DOWN, (): TTruckState => TRUCK_STATE.DOWN)
		.exhaustive();

export const stackOffset = (index: number, spacing: number): TPoint => {
	const ring = Math.floor(index / 6) + 1;
	const angle = (index % 6) * (Math.PI / 3) + ring * 0.4;
	return index === 0 ? [0, 0] : [Math.cos(angle) * spacing * ring, Math.sin(angle) * spacing * ring];
};

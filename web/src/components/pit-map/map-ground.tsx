import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { match } from "ts-pattern";
import { centroid, pathData, pointsAttribute, type TPath } from "../../lib/geometry";
import { AREA_KIND, NODE_KIND, type TAreaKind } from "../../shared/domain";
import type { TArea, TNetwork, TNode, TPoint, TRoad } from "../../shared/types/network";
import styles from "./map.module.css";

type TMapGroundProps = { network: TNetwork };

const CONTOUR_SCALES = [0.82, 0.64];
const BAY_SIZE = 46;
const AREA_LABEL_DROP = 90;
const HATCH_ID = "hatch";

const areaClass = (kind: TAreaKind): string =>
	match(kind)
		.with(AREA_KIND.PIT, (): string => styles.pit ?? "")
		.with(AREA_KIND.BENCH, (): string => styles.bench ?? "")
		.with(AREA_KIND.DUMP, (): string => styles.dump ?? "")
		.with(AREA_KIND.STOCKPILE, (): string => styles.stockpile ?? "")
		.with(AREA_KIND.WATER, (): string => styles.water ?? "")
		.with(AREA_KIND.WORKSHOP, (): string => styles.workshop ?? "")
		.exhaustive();

const shrink = (points: TPath, scale: number): TPath => {
	const [cx, cy] = centroid(points);
	return A.map(
		points,
		(point: TPoint): TPoint => [cx + (point[0] - cx) * scale, cy + (point[1] - cy) * scale],
	);
};

const renderArea = (area: TArea): ReactElement => (
	<g key={area.id}>
		<polygon className={`${styles.area} ${areaClass(area.kind)}`} points={pointsAttribute(area.points)} />
		{area.kind === AREA_KIND.PIT
			? A.map(
					CONTOUR_SCALES,
					(scale: number): ReactElement => (
						<polygon
							key={scale}
							className={styles.contour}
							points={pointsAttribute(shrink(area.points, scale))}
						/>
					),
				)
			: null}
	</g>
);

const renderAreaLabel = (area: TArea): ReactElement => {
	const [x] = centroid(area.points);
	const y = Math.min(...A.map(area.points, (point: TPoint): number => point[1])) + AREA_LABEL_DROP;
	return (
		<text key={area.id} className={styles.areaLabel} x={x} y={y} textAnchor="middle">
			{area.name}
		</text>
	);
};

const renderRoad = (road: TRoad): ReactElement => {
	const d = pathData(road.points);
	return road.single_lane ? (
		<g key={road.id}>
			<path className={styles.laneEdge} d={d} />
			<path className={styles.laneSurface} d={d} />
			<path className={styles.laneMark} d={d} />
		</g>
	) : (
		<g key={road.id}>
			<path className={styles.roadEdge} d={d} />
			<path className={styles.roadSurface} d={d} />
		</g>
	);
};

const renderBay = (bay: TNode): ReactElement => (
	<rect
		key={bay.id}
		className={styles.bay}
		x={bay.x - BAY_SIZE / 2}
		y={bay.y - BAY_SIZE / 2}
		width={BAY_SIZE}
		height={BAY_SIZE}
		rx={8}
	/>
);

const labelled = (area: TArea): boolean => area.kind === AREA_KIND.PIT;

const isBay = (node: TNode): boolean => node.kind === NODE_KIND.PASSING_BAY;

export const MapGround: FC<TMapGroundProps> = (props): ReactElement => (
	<g>
		<defs>
			<pattern
				id={HATCH_ID}
				width="28"
				height="28"
				patternUnits="userSpaceOnUse"
				patternTransform="rotate(45)"
			>
				<rect width="28" height="28" fill="var(--color-sand-deep)" />
				<line x1="0" y1="0" x2="0" y2="28" stroke="var(--color-road-edge)" strokeWidth="5" />
			</pattern>
		</defs>
		{A.map(props.network.areas, renderArea)}
		{A.map(A.filter(props.network.areas, labelled), renderAreaLabel)}
		{A.map(props.network.roads, renderRoad)}
		{A.map(A.filter(props.network.nodes, isBay), renderBay)}
	</g>
);

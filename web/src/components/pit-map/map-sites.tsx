import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { match } from "ts-pattern";
import { nodeById } from "../../lib/geometry";
import { MATERIAL_LABEL } from "../../messages/domain/message";
import { LIVE_MESSAGE } from "../../messages/live/message";
import { EXCAVATOR_STATE, type TExcavatorState } from "../../shared/domain";
import type { TExcavatorLive } from "../../shared/types/live";
import type { TNetwork, TNode } from "../../shared/types/network";
import styles from "./map.module.css";

export const SITE_LAYER = { MARKERS: "markers", LABELS: "labels" } as const;
export type TSiteLayer = (typeof SITE_LAYER)[keyof typeof SITE_LAYER];

type TMapSitesProps = {
	network: TNetwork;
	excavators: TExcavatorLive[] | null;
	fuelQueue: number;
	layer: TSiteLayer;
};

type TSite = {
	key: string;
	node: TNode;
	title: string;
	sub: string;
	glyph: string;
	ring: string;
	queue: number;
};

const RING = 62;
const LABEL_GAP = 150;
const SUB_GAP = 44;
const BADGE_R = 34;
const EXCAVATOR_GLYPH = "M-34 18h50l12-18h-18l-10-22h-20l-6 22h-8zM18 0l18-30l14 6l-14 26z";
const DUMP_GLYPH = "M-34 22h68l-34-52z";
const FUEL_GLYPH = "M0-34c14 18 26 30 26 44a26 26 0 01-52 0c0-14 12-26 26-44z";

const ringClass = (state: TExcavatorState | undefined): string =>
	match(state)
		.with(EXCAVATOR_STATE.LOADING, (): string => `${styles.siteRing} ${styles.siteLoading}`)
		.with(EXCAVATOR_STATE.IDLE, (): string => `${styles.siteRing} ${styles.siteIdle}`)
		.with(EXCAVATOR_STATE.DOWN, (): string => `${styles.siteRing} ${styles.siteDown}`)
		.with(undefined, (): string => styles.siteRing ?? "")
		.exhaustive();

const badge = (count: number): ReactElement | null =>
	count > 0 ? (
		<g transform={`translate(${RING * 0.8}, ${-RING * 0.8})`}>
			<circle className={styles.badge} r={BADGE_R} />
			<text className={styles.badgeText} textAnchor="middle" dy="14">
				{count}
			</text>
		</g>
	) : null;

const sites = (props: TMapSitesProps): TSite[] => {
	const live = (id: string): TExcavatorLive | undefined =>
		A.find(props.excavators ?? [], (row: TExcavatorLive): boolean => row.id === id) ?? undefined;
	const excavators = A.filterMap(props.network.excavators, (spec): TSite | undefined => {
		const node = nodeById(props.network.nodes, spec.node);
		const row = live(spec.id);
		return node
			? {
					key: spec.id,
					node,
					title: spec.id,
					sub: MATERIAL_LABEL[spec.material],
					glyph: EXCAVATOR_GLYPH,
					ring: ringClass(row?.state),
					queue: row?.queue ?? 0,
				}
			: undefined;
	});
	const dumps = A.filterMap(props.network.destinations, (spec): TSite | undefined => {
		const node = nodeById(props.network.nodes, spec.node);
		return node
			? {
					key: spec.id,
					node,
					title: spec.id,
					sub: spec.name,
					glyph: DUMP_GLYPH,
					ring: styles.siteRing ?? "",
					queue: 0,
				}
			: undefined;
	});
	const fuel = nodeById(props.network.nodes, props.network.fuel_bay.node);
	const bay: TSite[] = fuel
		? [
				{
					key: fuel.id,
					node: fuel,
					title: LIVE_MESSAGE.FUEL_BAY,
					sub: "",
					glyph: FUEL_GLYPH,
					ring: styles.siteRing ?? "",
					queue: props.fuelQueue,
				},
			]
		: [];
	return [...dumps, ...excavators, ...bay];
};

const renderMarker = (site: TSite): ReactElement => (
	<g key={site.key} transform={`translate(${site.node.x}, ${site.node.y})`}>
		<title>{site.title}</title>
		<circle className={site.ring} r={RING} />
		<path className={styles.siteGlyph} d={site.glyph} />
		{badge(site.queue)}
	</g>
);

const renderLabel = (site: TSite): ReactElement => (
	<g key={site.key} transform={`translate(${site.node.x}, ${site.node.y})`}>
		<text className={styles.siteLabel} textAnchor="middle" y={-LABEL_GAP + SUB_GAP}>
			{site.title}
		</text>
		{site.sub ? (
			<text className={styles.siteSub} textAnchor="middle" y={LABEL_GAP}>
				{site.sub}
			</text>
		) : null}
	</g>
);

export const MapSites: FC<TMapSitesProps> = (props): ReactElement => (
	<g>{A.map(sites(props), props.layer === SITE_LAYER.MARKERS ? renderMarker : renderLabel)}</g>
);

import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { match } from "ts-pattern";
import { formatNumber } from "../../lib/format";
import { APP_MESSAGE } from "../../messages/app/message";
import { SENSORS_MESSAGE } from "../../messages/sensors/message";
import type { TGpsFix } from "../../shared/types/sensors";
import styles from "./trucks.module.css";

type TMapFixesProps = { fixes: TGpsFix[] };

const RADIUS = 20;
const LABEL_OFFSET = -32;
const STOPPED_KMH = 3;

export const isHolding = (fix: TGpsFix): boolean => !fix.in_service_zone && fix.speed_kmh < STOPPED_KMH;

const fixClass = (fix: TGpsFix): string =>
	match({ served: fix.in_service_zone, holding: isHolding(fix) })
		.with({ served: true }, (): string => styles.fixServed ?? "")
		.with({ holding: true }, (): string => styles.fixHolding ?? "")
		.otherwise((): string => styles.fix ?? "");

const describe = (fix: TGpsFix): string =>
	`${fix.truck_id}${APP_MESSAGE.SEPARATOR}${formatNumber(fix.speed_kmh, 1)} ${SENSORS_MESSAGE.KMH}`;

const renderFix = (fix: TGpsFix): ReactElement => (
	<g key={fix.truck_id} transform={`translate(${fix.x}, ${fix.y})`}>
		<title>{describe(fix)}</title>
		<circle className={fixClass(fix)} r={RADIUS} />
		{isHolding(fix) ? (
			<text className={styles.fixLabel} textAnchor="middle" y={LABEL_OFFSET}>
				{fix.truck_id}
			</text>
		) : null}
	</g>
);

export const MapFixes: FC<TMapFixesProps> = (props): ReactElement => <g>{A.map(props.fixes, renderFix)}</g>;

import { A } from "@mobily/ts-belt";
import type { CSSProperties, FC, ReactElement } from "react";
import { Panel } from "../../../components/panel";
import { TableScroll } from "../../../components/table-scroll";
import { formatMinutes, formatNumber, formatTph } from "../../../lib/format";
import { PLAN_MESSAGE } from "../../../messages/plan/message";
import type { TRouteFlow } from "../../../shared/types/reports";
import styles from "./plan.module.css";

type TRouteTableProps = { routes: TRouteFlow[] };

const ARROW = " → ";
const PERCENT_SCALE = 100;

const barStyle = (route: TRouteFlow, peak: number): CSSProperties => ({
	width: `${(route.tph / peak) * PERCENT_SCALE}%`,
});

export const RouteTable: FC<TRouteTableProps> = (props): ReactElement => {
	const peak = Math.max(1, ...A.map(props.routes, (route: TRouteFlow): number => route.tph));
	return (
		<Panel title={PLAN_MESSAGE.ROUTES} flush>
			<TableScroll>
				<table className={styles.table}>
					<thead>
						<tr>
							<th>{PLAN_MESSAGE.ROUTE}</th>
							<th className={styles.num}>{PLAN_MESSAGE.RATE}</th>
							<th className={styles.num}>{PLAN_MESSAGE.TRUCKS}</th>
							<th className={styles.num}>{PLAN_MESSAGE.CYCLE}</th>
						</tr>
					</thead>
					<tbody>
						{A.map(
							props.routes,
							(route: TRouteFlow): ReactElement => (
								<tr key={`${route.excavator_id}${ARROW}${route.destination_id}`}>
									<td>
										<strong>{route.excavator_id}</strong>
										{ARROW}
										{route.destination_id}
										<div className={styles.rateBar} style={barStyle(route, peak)} />
									</td>
									<td className={styles.num}>{formatTph(route.tph)}</td>
									<td className={styles.num}>{formatNumber(route.trucks, 1)}</td>
									<td className={styles.num}>{formatMinutes(route.cycle_minutes)}</td>
								</tr>
							),
						)}
					</tbody>
				</table>
			</TableScroll>
		</Panel>
	);
};

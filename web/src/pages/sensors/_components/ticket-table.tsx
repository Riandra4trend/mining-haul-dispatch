import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { Panel } from "../../../components/panel";
import { TableScroll } from "../../../components/table-scroll";
import { clockTime, formatNumber } from "../../../lib/format";
import { PAYLOAD_SOURCE_LABEL } from "../../../messages/domain/message";
import { SENSORS_MESSAGE } from "../../../messages/sensors/message";
import type { TWeighbridgeTicket } from "../../../shared/types/sensors";
import styles from "./sensors.module.css";

type TTicketTableProps = { tickets: TWeighbridgeTicket[]; shiftStartMinute: number };

export const TicketTable: FC<TTicketTableProps> = (props): ReactElement => (
	<Panel title={SENSORS_MESSAGE.TICKETS_TITLE} flush>
		<TableScroll>
			<table className={styles.table}>
				<thead>
					<tr>
						<th>{SENSORS_MESSAGE.TICKET}</th>
						<th>{SENSORS_MESSAGE.TIME}</th>
						<th>{SENSORS_MESSAGE.TRUCK}</th>
						<th className={styles.num}>{SENSORS_MESSAGE.GROSS}</th>
						<th className={styles.num}>{SENSORS_MESSAGE.NET}</th>
						<th>{SENSORS_MESSAGE.SOURCE}</th>
					</tr>
				</thead>
				<tbody>
					{A.map(
						props.tickets,
						(ticket: TWeighbridgeTicket): ReactElement => (
							<tr key={ticket.ticket_id}>
								<td className={styles.mono}>{ticket.ticket_id}</td>
								<td className={styles.mono}>{clockTime(props.shiftStartMinute, ticket.time_min)}</td>
								<td className={styles.mono}>{ticket.truck_id}</td>
								<td className={styles.num}>{formatNumber(ticket.gross_t, 1)}</td>
								<td className={styles.num}>{formatNumber(ticket.net_t, 1)}</td>
								<td>{PAYLOAD_SOURCE_LABEL[ticket.source]}</td>
							</tr>
						),
					)}
				</tbody>
			</table>
		</TableScroll>
	</Panel>
);

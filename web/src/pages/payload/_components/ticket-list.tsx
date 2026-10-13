import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { match } from "ts-pattern";
import { Panel } from "../../../components/panel";
import { TableScroll } from "../../../components/table-scroll";
import { clockTime, formatNumber, formatPercent } from "../../../lib/format";
import { PAYLOAD_SOURCE_LABEL } from "../../../messages/domain/message";
import { PAYLOAD_MESSAGE } from "../../../messages/payload/message";
import type { TTicket } from "../../../shared/types/reports";
import styles from "./payload.module.css";

type TTicketListProps = { tickets: TTicket[]; targetT: number; shiftStartMinute: number };

const PERCENT_SCALE = 100;
const OVER_110 = 110;
const OVER_120 = 120;
const ROWS = 10;
const NONE = "";

export const shareClass = (percent: number): string =>
	match(percent)
		.when(
			(value: number): boolean => value > OVER_120,
			(): string => styles.over120 ?? NONE,
		)
		.when(
			(value: number): boolean => value > OVER_110,
			(): string => styles.over110 ?? NONE,
		)
		.otherwise((): string => NONE);

const renderTicket = (ticket: TTicket, props: TTicketListProps): ReactElement => {
	const share = (ticket.net_t / props.targetT) * PERCENT_SCALE;
	return (
		<tr key={ticket.ticket_id}>
			<td className={styles.mono}>{ticket.ticket_id}</td>
			<td className={styles.mono}>{clockTime(props.shiftStartMinute, ticket.time_min)}</td>
			<td className={styles.mono}>{ticket.truck_id}</td>
			<td className={styles.mono}>{ticket.excavator_id}</td>
			<td className={styles.mono}>{ticket.destination_id}</td>
			<td className={styles.num}>{formatNumber(ticket.net_t, 1)}</td>
			<td className={`${styles.num} ${shareClass(share)}`}>{formatPercent(share, 1)}</td>
			<td>{PAYLOAD_SOURCE_LABEL[ticket.source]}</td>
		</tr>
	);
};

export const TicketList: FC<TTicketListProps> = (props): ReactElement => (
	<Panel title={PAYLOAD_MESSAGE.TICKETS} flush>
		<TableScroll>
			<table className={styles.table}>
				<thead>
					<tr>
						<th>{PAYLOAD_MESSAGE.TICKET}</th>
						<th>{PAYLOAD_MESSAGE.TIME}</th>
						<th>{PAYLOAD_MESSAGE.TRUCK}</th>
						<th>{PAYLOAD_MESSAGE.EXCAVATOR}</th>
						<th>{PAYLOAD_MESSAGE.DESTINATION}</th>
						<th className={styles.num}>{PAYLOAD_MESSAGE.NET}</th>
						<th className={styles.num}>{PAYLOAD_MESSAGE.OF_TARGET}</th>
						<th>{PAYLOAD_MESSAGE.SOURCE}</th>
					</tr>
				</thead>
				<tbody>
					{A.map(A.take(props.tickets, ROWS), (ticket: TTicket): ReactElement => renderTicket(ticket, props))}
				</tbody>
			</table>
		</TableScroll>
	</Panel>
);

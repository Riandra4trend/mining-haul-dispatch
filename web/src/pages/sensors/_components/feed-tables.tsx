import { A } from "@mobily/ts-belt";
import type { CSSProperties, FC, ReactElement } from "react";
import { Panel } from "../../../components/panel";
import { TableScroll } from "../../../components/table-scroll";
import { formatNumber, formatPercent } from "../../../lib/format";
import { CAMERA_KIND_LABEL } from "../../../messages/domain/message";
import { SENSORS_MESSAGE } from "../../../messages/sensors/message";
import type { TCameraCount, TFuelReading } from "../../../shared/types/sensors";
import styles from "./sensors.module.css";

type TCameraTableProps = { cameras: TCameraCount[] };

type TFuelTableProps = { readings: TFuelReading[]; lowPct: number };

const FUEL_ROWS = 8;
const PERCENT_SCALE = 100;

export const CameraTable: FC<TCameraTableProps> = (props): ReactElement => (
	<Panel title={SENSORS_MESSAGE.CAMERAS_TITLE} flush>
		<TableScroll>
			<table className={styles.table}>
				<thead>
					<tr>
						<th>{SENSORS_MESSAGE.CAMERA}</th>
						<th>{SENSORS_MESSAGE.KIND}</th>
						<th className={styles.num}>{SENSORS_MESSAGE.COUNT}</th>
						<th className={styles.num}>{SENSORS_MESSAGE.CONFIDENCE}</th>
					</tr>
				</thead>
				<tbody>
					{A.map(
						props.cameras,
						(camera: TCameraCount): ReactElement => (
							<tr key={camera.camera_id}>
								<td className={styles.mono}>{camera.camera_id}</td>
								<td>{CAMERA_KIND_LABEL[camera.kind]}</td>
								<td className={styles.num}>{formatNumber(camera.trucks)}</td>
								<td className={styles.num}>{formatPercent(camera.confidence * PERCENT_SCALE, 0)}</td>
							</tr>
						),
					)}
				</tbody>
			</table>
		</TableScroll>
	</Panel>
);

const fillStyle = (percent: number): CSSProperties => ({ width: `${Math.min(PERCENT_SCALE, percent)}%` });

export const FuelTable: FC<TFuelTableProps> = (props): ReactElement => (
	<Panel title={SENSORS_MESSAGE.FUEL_TITLE} flush>
		<TableScroll>
			<table className={styles.table}>
				<thead>
					<tr>
						<th>{SENSORS_MESSAGE.TRUCK}</th>
						<th>{SENSORS_MESSAGE.LEVEL}</th>
						<th className={styles.num}>{SENSORS_MESSAGE.LITRES}</th>
					</tr>
				</thead>
				<tbody>
					{A.map(
						A.take(props.readings, FUEL_ROWS),
						(reading: TFuelReading): ReactElement => (
							<tr key={reading.truck_id}>
								<td className={styles.mono}>{reading.truck_id}</td>
								<td>
									<div className={styles.level}>
										<div className={styles.levelTrack}>
											<div
												className={reading.percent < props.lowPct ? styles.levelLow : styles.levelFill}
												style={fillStyle(reading.percent)}
											/>
										</div>
										<span className={styles.mono}>{formatPercent(reading.percent, 0)}</span>
									</div>
								</td>
								<td className={styles.num}>{formatNumber(reading.litres)}</td>
							</tr>
						),
					)}
				</tbody>
			</table>
		</TableScroll>
	</Panel>
);

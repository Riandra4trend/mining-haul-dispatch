import { A } from "@mobily/ts-belt";
import type { ChangeEvent, FC, ReactElement } from "react";
import { Panel } from "../../../components/panel";
import { ErrorState } from "../../../components/states";
import uiStyles from "../../../components/ui.module.css";
import { formatNumber, formatTph } from "../../../lib/format";
import { PLAN_MESSAGE } from "../../../messages/plan/message";
import type { TExcavatorSpec } from "../../../shared/types/network";
import type { TPlan, TWhatIfInput } from "../../../shared/types/reports";
import styles from "./plan.module.css";

type TWhatIfCardProps = {
	excavators: TExcavatorSpec[];
	input: TWhatIfInput;
	result: TPlan | undefined;
	pending: boolean;
	error: unknown;
	onTrucks: (trucks: number) => void;
	onToggle: (excavatorId: string) => void;
	onRun: () => void;
};

const MIN_TRUCKS = 12;
const MAX_TRUCKS = 36;

export const WhatIfCard: FC<TWhatIfCardProps> = (props): ReactElement => (
	<Panel title={PLAN_MESSAGE.WHAT_IF}>
		<div className={styles.form}>
			<p className={styles.field}>{PLAN_MESSAGE.WHAT_IF_NOTE}</p>
			<label className={styles.field}>
				<span>
					{PLAN_MESSAGE.TRUCK_COUNT}: <strong className="num">{props.input.trucks}</strong>
				</span>
				<input
					type="range"
					min={MIN_TRUCKS}
					max={MAX_TRUCKS}
					value={props.input.trucks}
					onChange={(event: ChangeEvent<HTMLInputElement>): void =>
						props.onTrucks(Number(event.target.value))
					}
				/>
			</label>
			<fieldset className={styles.checks}>
				<legend>{PLAN_MESSAGE.EXCAVATOR_DOWN}</legend>
				{A.map(
					props.excavators,
					(spec: TExcavatorSpec): ReactElement => (
						<label key={spec.id}>
							<input
								type="checkbox"
								checked={A.includes(props.input.excavators_down, spec.id)}
								onChange={(): void => props.onToggle(spec.id)}
							/>{" "}
							{spec.id}
						</label>
					),
				)}
			</fieldset>
			<button type="button" className={uiStyles.button} onClick={props.onRun} disabled={props.pending}>
				{PLAN_MESSAGE.RUN}
			</button>
			{props.error ? <ErrorState error={props.error} /> : null}
			{props.result ? (
				<div className={styles.result}>
					<strong>
						{PLAN_MESSAGE.RESULT} {props.input.trucks} {PLAN_MESSAGE.TRUCKS.toLowerCase()}:{" "}
						{formatTph(props.result.total_tph)}
					</strong>
					<span className="num">
						{PLAN_MESSAGE.REQUIRED}: {formatNumber(props.result.trucks_required, 1)} /{" "}
						{formatNumber(props.result.trucks_effective, 1)}
					</span>
					{A.map(
						props.result.notes,
						(note: string): ReactElement => (
							<span key={note}>{note}</span>
						),
					)}
				</div>
			) : null}
		</div>
	</Panel>
);

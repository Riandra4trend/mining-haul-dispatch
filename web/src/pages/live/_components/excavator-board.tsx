import { A } from "@mobily/ts-belt";
import type { CSSProperties, FC, ReactElement } from "react";
import { match, P } from "ts-pattern";
import { StatusPill } from "../../../components/status-pill";
import { TONE, type TTone } from "../../../components/tone";
import uiStyles from "../../../components/ui.module.css";
import { formatMinutes, formatNumber, formatTph } from "../../../lib/format";
import { APP_MESSAGE } from "../../../messages/app/message";
import { EXCAVATOR_STATE_LABEL, MATERIAL_LABEL } from "../../../messages/domain/message";
import { LIVE_MESSAGE } from "../../../messages/live/message";
import { EXCAVATOR_STATE, type TExcavatorState } from "../../../shared/domain";
import type { TExcavatorLive } from "../../../shared/types/live";
import styles from "./board.module.css";

type TExcavatorBoardProps = { excavators: TExcavatorLive[] };

const stateTone = (state: TExcavatorState): TTone =>
	match(state)
		.with(EXCAVATOR_STATE.LOADING, (): TTone => TONE.FLOW)
		.with(EXCAVATOR_STATE.IDLE, (): TTone => TONE.WARNING)
		.with(EXCAVATOR_STATE.DOWN, (): TTone => TONE.DANGER)
		.exhaustive();

const width = (value: number, max: number): CSSProperties => ({
	width: `${Math.min(100, (value / max) * 100)}%`,
});

const gapText = (behind: number | null): string =>
	match(behind)
		.with(P.nullish, (): string => LIVE_MESSAGE.NO_PLAN)
		.with(P.number.gte(0), (minutes: number): string => `${formatMinutes(minutes)} ${LIVE_MESSAGE.BEHIND}`)
		.otherwise((minutes: number): string => `${formatMinutes(-minutes)} ${LIVE_MESSAGE.AHEAD}`);

const renderFace = (face: TExcavatorLive): ReactElement => (
	<article key={face.id} className={`${uiStyles.panel} ${styles.face}`}>
		<div className={styles.faceHead}>
			<div>
				<div className={styles.faceName}>{face.id}</div>
				<div className={styles.faceMeta}>
					{MATERIAL_LABEL[face.material]}
					{APP_MESSAGE.SEPARATOR}
					{formatTph(face.dig_rate_tph)}
				</div>
			</div>
			<StatusPill tone={stateTone(face.state)} label={EXCAVATOR_STATE_LABEL[face.state]} />
		</div>
		<div className={styles.bars}>
			<div className={styles.barRow}>
				<span>{LIVE_MESSAGE.PLANNED}</span>
				<div className={styles.barTrack}>
					<div className={styles.barPlan} style={width(face.planned_tph, face.dig_rate_tph)} />
				</div>
				<span className={styles.barValue}>{formatNumber(face.planned_tph)}</span>
			</div>
			<div className={styles.barRow}>
				<span>{LIVE_MESSAGE.ACTUAL}</span>
				<div className={styles.barTrack}>
					<div className={styles.barActual} style={width(face.actual_tph, face.dig_rate_tph)} />
				</div>
				<span className={styles.barValue}>{formatNumber(face.actual_tph)}</span>
			</div>
		</div>
		<div className={styles.faceMeta}>
			{LIVE_MESSAGE.QUEUE} {formatNumber(face.queue)}
			{APP_MESSAGE.SEPARATOR}
			{gapText(face.behind_min)}
		</div>
	</article>
);

export const ExcavatorBoard: FC<TExcavatorBoardProps> = (props): ReactElement => (
	<section aria-label={LIVE_MESSAGE.BOARD_TITLE}>
		<div className={styles.board}>{A.map(props.excavators, renderFace)}</div>
	</section>
);

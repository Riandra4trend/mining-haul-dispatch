import type { CSSProperties, FC, ReactElement } from "react";
import { Panel } from "../../../components/panel";
import { StatusPill } from "../../../components/status-pill";
import { TONE } from "../../../components/tone";
import { formatNumber, formatPercent } from "../../../lib/format";
import { linearScale, type TDomain } from "../../../lib/scales";
import { APP_MESSAGE } from "../../../messages/app/message";
import { KPI_MESSAGE } from "../../../messages/kpi/message";
import { PLAN_MESSAGE } from "../../../messages/plan/message";
import type { TQualityBand } from "../../../shared/types/network";
import type { TBlend } from "../../../shared/types/reports";
import styles from "./plan.module.css";

type TBlendCardProps = { blend: TBlend | null; band: TQualityBand };

const CV_RANGE: TDomain = { min: 4700, max: 6000 };
const ASH_RANGE: TDomain = { min: 4, max: 13 };
const PERCENT: TDomain = { min: 0, max: 100 };

const bandStyle = (low: number, high: number, range: TDomain): CSSProperties => {
	const scale = linearScale(range, PERCENT);
	return { left: `${scale(low)}%`, width: `${scale(high) - scale(low)}%` };
};

const markerStyle = (value: number, range: TDomain): CSSProperties => ({
	left: `${Math.min(100, Math.max(0, linearScale(range, PERCENT)(value)))}%`,
});

export const BlendCard: FC<TBlendCardProps> = (props): ReactElement => {
	const blend = props.blend;
	const pill = blend?.within_band ? (
		<StatusPill tone={TONE.FLOW} label={PLAN_MESSAGE.IN_BAND} />
	) : (
		<StatusPill tone={TONE.WARNING} label={PLAN_MESSAGE.OUT_BAND} />
	);
	return (
		<Panel title={PLAN_MESSAGE.BLEND} actions={pill}>
			<div className={styles.gauge}>
				<div className={styles.gaugeHead}>
					<span>{PLAN_MESSAGE.CV}</span>
					<span className="num">
						{formatNumber(blend?.cv_kcal_kg ?? null)} {KPI_MESSAGE.KCAL}
					</span>
				</div>
				<div className={styles.track}>
					<div className={styles.band} style={bandStyle(props.band.cv_min, props.band.cv_max, CV_RANGE)} />
					{blend && blend.tph > 0 ? (
						<div className={styles.marker} style={markerStyle(blend.cv_kcal_kg, CV_RANGE)} />
					) : null}
				</div>
			</div>
			<div className={styles.gauge}>
				<div className={styles.gaugeHead}>
					<span>{PLAN_MESSAGE.ASH}</span>
					<span className="num">{formatPercent(blend?.ash_pct ?? null)}</span>
				</div>
				<div className={styles.track}>
					<div className={styles.band} style={bandStyle(ASH_RANGE.min, props.band.ash_max, ASH_RANGE)} />
					{blend && blend.tph > 0 ? (
						<div className={styles.marker} style={markerStyle(blend.ash_pct, ASH_RANGE)} />
					) : null}
				</div>
			</div>
			<p className={styles.bandNote}>
				{PLAN_MESSAGE.BAND}: {formatNumber(props.band.cv_min)}
				{APP_MESSAGE.RANGE_JOIN}
				{formatNumber(props.band.cv_max)} {KPI_MESSAGE.KCAL}, {KPI_MESSAGE.ASH_MAX}{" "}
				{formatPercent(props.band.ash_max)}
			</p>
		</Panel>
	);
};

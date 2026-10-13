import type { FC, ReactElement, ReactNode } from "react";
import styles from "./kpi-tile.module.css";
import { TONE, type TTone } from "./tone";
import uiStyles from "./ui.module.css";

type TKpiTileProps = {
	label: string;
	value: string;
	foot?: ReactNode;
	tone?: TTone;
	chart?: ReactNode;
};

export const KpiTile: FC<TKpiTileProps> = (props): ReactElement => {
	const toneClass = styles[`tone${props.tone ?? TONE.NEUTRAL}`] ?? "";
	return (
		<div className={`${uiStyles.panel} ${styles.kpi}`}>
			<span className={styles.kpiLabel}>{props.label}</span>
			<span className={`${styles.kpiValue} ${toneClass}`} title={props.value}>
				{props.value}
			</span>
			<div className={styles.kpiFoot}>
				<span className={styles.kpiFootText}>{props.foot}</span>
				{props.chart}
			</div>
		</div>
	);
};

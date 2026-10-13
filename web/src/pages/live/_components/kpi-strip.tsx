import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { KpiTile } from "../../../components/kpi-tile";
import { Sparkline } from "../../../components/sparkline";
import { KPI_MESSAGE } from "../../../messages/kpi/message";
import type { TLiveState } from "../../../shared/types/live";
import type { TQualityBand } from "../../../shared/types/network";
import { kpiTiles, type TKpiTileSpec } from "../_utils/kpi-tiles";
import styles from "./live.module.css";

type TKpiStripProps = { state: TLiveState; band: TQualityBand | undefined; series: readonly number[] };

const SPARK_WIDTH = 60;

export const KpiStrip: FC<TKpiStripProps> = (props): ReactElement => (
	<div className={styles.kpis}>
		{A.map(
			kpiTiles(props.state, props.band),
			(tile: TKpiTileSpec): ReactElement => (
				<KpiTile
					key={tile.key}
					label={tile.label}
					value={tile.value}
					foot={tile.foot}
					tone={tile.tone}
					chart={
						tile.spark ? (
							<Sparkline values={props.series} label={KPI_MESSAGE.TONNES_PER_HOUR} width={SPARK_WIDTH} />
						) : null
					}
				/>
			),
		)}
	</div>
);

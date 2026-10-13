import { A, D } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { PAYLOAD_BAND_LABEL } from "../../../messages/domain/message";
import { PAYLOAD_BAND, type TPayloadBand } from "../../../shared/domain";
import styles from "./payload.module.css";

const BANDS = D.values(PAYLOAD_BAND) as readonly TPayloadBand[];
const SWATCH_BOX = "0 0 10 10";
const SWATCH_SIZE = 10;

export const BandLegend: FC = (): ReactElement => (
	<div className={styles.legend}>
		{A.map(
			BANDS,
			(band: TPayloadBand): ReactElement => (
				<span key={band}>
					<svg className={styles.swatch} viewBox={SWATCH_BOX} aria-hidden="true">
						<rect className={styles[`bar${band}`]} width={SWATCH_SIZE} height={SWATCH_SIZE} />
					</svg>
					{PAYLOAD_BAND_LABEL[band]}
				</span>
			),
		)}
	</div>
);

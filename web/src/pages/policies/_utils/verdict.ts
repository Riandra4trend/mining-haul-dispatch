import { match } from "ts-pattern";
import { TONE, type TTone } from "../../../components/tone";
import { KPI_BETTER_HIGH } from "../../../messages/kpi/message";
import type { TDifference } from "../../../shared/types/reports";

export const isImprovement = (difference: TDifference): boolean =>
	KPI_BETTER_HIGH[difference.kpi] ? difference.interval.mean > 0 : difference.interval.mean < 0;

export const verdictTone = (difference: TDifference): TTone =>
	match({ conclusive: difference.conclusive, better: isImprovement(difference) })
		.with({ conclusive: false }, (): TTone => TONE.NEUTRAL)
		.with({ better: true }, (): TTone => TONE.FLOW)
		.otherwise((): TTone => TONE.WARNING);

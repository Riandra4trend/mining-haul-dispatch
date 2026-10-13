import { match } from "ts-pattern";
import { TONE, type TTone } from "../components/tone";
import { DECISION_KIND, type TDecisionKind } from "../shared/domain";

export const kindTone = (kind: TDecisionKind): TTone =>
	match(kind)
		.with(DECISION_KIND.ASSIGN, (): TTone => TONE.PRIMARY)
		.with(DECISION_KIND.ROUTE, (): TTone => TONE.FLOW)
		.with(DECISION_KIND.REFUEL, (): TTone => TONE.WARNING)
		.with(DECISION_KIND.WAIT, (): TTone => TONE.NEUTRAL)
		.exhaustive();

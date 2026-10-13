import type { UseQueryResult } from "@tanstack/react-query";
import type { FC, ReactElement } from "react";
import { match, P } from "ts-pattern";
import { Panel } from "../../../components/panel";
import { EmptyState, ErrorState, Skeleton } from "../../../components/states";
import { DECISIONS_MESSAGE } from "../../../messages/decisions/message";
import type { TDecisionDetail } from "../../../shared/types/reports";
import { DecisionReasoning } from "./decision-reasoning";

type TDecisionDetailProps = {
	query: UseQueryResult<TDecisionDetail>;
	shiftStartMinute: number;
	hasSelection: boolean;
};

const SKELETON_PX = 220;
const TITLE_ID_PREFIX = " #";

export const DecisionDetail: FC<TDecisionDetailProps> = (props): ReactElement => {
	const detail = props.query.data;
	const title = detail
		? `${DECISIONS_MESSAGE.DETAIL_TITLE}${TITLE_ID_PREFIX}${detail.id}`
		: DECISIONS_MESSAGE.DETAIL_TITLE;
	const body = match({ selected: props.hasSelection, error: props.query.error, detail })
		.with({ selected: false }, (): ReactElement => <EmptyState title={DECISIONS_MESSAGE.SELECT} />)
		.with(
			{ detail: P.nonNullable },
			(found): ReactElement => (
				<DecisionReasoning detail={found.detail} shiftStartMinute={props.shiftStartMinute} />
			),
		)
		.with(
			{ error: P.nonNullable },
			(failed): ReactElement => (
				<ErrorState error={failed.error} onRetry={(): void => void props.query.refetch()} />
			),
		)
		.otherwise((): ReactElement => <Skeleton height={SKELETON_PX} />);
	return <Panel title={title}>{body}</Panel>;
};

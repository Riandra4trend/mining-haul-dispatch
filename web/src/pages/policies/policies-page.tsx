import type { FC, ReactElement } from "react";
import { match, P } from "ts-pattern";
import { PageHeader } from "../../components/page-header";
import { Panel } from "../../components/panel";
import { ErrorState, Skeleton } from "../../components/states";
import { POLICIES_MESSAGE } from "../../messages/policies/message";
import { COMPARISON_STATUS } from "../../shared/domain";
import { VIEW } from "../../shared/view";
import { ComparisonProgress } from "./_components/comparison-progress";
import { ComparisonResults } from "./_components/comparison-results";
import { type TPoliciesReady, useComparison } from "./_hooks/use-comparison";

const SKELETON_PX = 320;

const readyBody = (ready: TPoliciesReady): ReactElement =>
	match(ready.comparison)
		.with(
			{ status: COMPARISON_STATUS.READY, result: P.nonNullable },
			(done): ReactElement => <ComparisonResults result={done.result} ablation={ready.ablation} />,
		)
		.with(
			{ status: COMPARISON_STATUS.FAILED },
			(): ReactElement => <Panel title={POLICIES_MESSAGE.TITLE}>{POLICIES_MESSAGE.FAILED}</Panel>,
		)
		.otherwise((): ReactElement => <ComparisonProgress view={ready.comparison} />);

export const PoliciesPage: FC = (): ReactElement => {
	const state = useComparison();
	const body = match(state)
		.with({ view: VIEW.READY }, readyBody)
		.with(
			{ view: VIEW.ERROR },
			(failed): ReactElement => (
				<Panel title={POLICIES_MESSAGE.TITLE}>
					<ErrorState error={failed.error} onRetry={failed.retry} />
				</Panel>
			),
		)
		.with({ view: VIEW.LOADING }, (): ReactElement => <Skeleton height={SKELETON_PX} />)
		.exhaustive();
	return (
		<>
			<PageHeader title={POLICIES_MESSAGE.TITLE} subtitle={POLICIES_MESSAGE.SUBTITLE} />
			{body}
		</>
	);
};

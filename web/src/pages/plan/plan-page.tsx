import type { FC, ReactElement } from "react";
import { match } from "ts-pattern";
import { PageHeader } from "../../components/page-header";
import { Panel } from "../../components/panel";
import { ErrorState, Skeleton } from "../../components/states";
import { PLAN_MESSAGE } from "../../messages/plan/message";
import { VIEW } from "../../shared/view";
import { PlanReady } from "./_components/plan-ready";
import { usePlanPage } from "./_hooks/use-plan";

const SKELETON_PX = 520;

export const PlanPage: FC = (): ReactElement => {
	const page = usePlanPage();
	const body = match(page.state)
		.with({ view: VIEW.READY }, (data): ReactElement => <PlanReady data={data} whatIf={page.whatIf} />)
		.with(
			{ view: VIEW.ERROR },
			(failed): ReactElement => (
				<Panel title={PLAN_MESSAGE.FLOW_MAP}>
					<ErrorState error={failed.error} onRetry={failed.retry} />
				</Panel>
			),
		)
		.with({ view: VIEW.LOADING }, (): ReactElement => <Skeleton height={SKELETON_PX} />)
		.exhaustive();
	return (
		<>
			<PageHeader title={PLAN_MESSAGE.TITLE} subtitle={PLAN_MESSAGE.SUBTITLE} />
			{body}
		</>
	);
};

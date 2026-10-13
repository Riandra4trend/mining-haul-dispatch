import type { FC, ReactElement } from "react";
import { match } from "ts-pattern";
import { PageHeader } from "../../components/page-header";
import { Panel } from "../../components/panel";
import { ErrorState, Skeleton } from "../../components/states";
import { LIVE_MESSAGE } from "../../messages/live/message";
import { VIEW } from "../../shared/view";
import { LiveReady } from "./_components/live-ready";
import { useLivePage } from "./_hooks/use-live-page";

const MAP_SKELETON_PX = 520;
const KPI_SKELETON_PX = 96;

export const LivePage: FC = (): ReactElement => {
	const page = useLivePage();
	const body = match(page)
		.with({ view: VIEW.READY }, (ready): ReactElement => <LiveReady ready={ready} />)
		.with(
			{ view: VIEW.ERROR },
			(failed): ReactElement => (
				<Panel title={LIVE_MESSAGE.MAP_TITLE}>
					<ErrorState error={failed.error} onRetry={failed.retry} />
				</Panel>
			),
		)
		.with(
			{ view: VIEW.LOADING },
			(): ReactElement => (
				<>
					<Skeleton height={KPI_SKELETON_PX} />
					<Skeleton height={MAP_SKELETON_PX} />
				</>
			),
		)
		.exhaustive();
	return (
		<>
			<PageHeader title={LIVE_MESSAGE.TITLE} subtitle={LIVE_MESSAGE.SUBTITLE} />
			{body}
		</>
	);
};

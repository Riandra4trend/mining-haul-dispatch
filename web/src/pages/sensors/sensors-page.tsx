import type { FC, ReactElement } from "react";
import { match } from "ts-pattern";
import { PageHeader } from "../../components/page-header";
import { Panel } from "../../components/panel";
import { ErrorState, Skeleton } from "../../components/states";
import { SENSORS_MESSAGE } from "../../messages/sensors/message";
import { VIEW } from "../../shared/view";
import { SensorsReady } from "./_components/sensors-ready";
import { useSensorsPage } from "./_hooks/use-sensors";

const TILES_SKELETON_PX = 96;
const MAP_SKELETON_PX = 520;

export const SensorsPage: FC = (): ReactElement => {
	const state = useSensorsPage();
	const body = match(state)
		.with({ view: VIEW.READY }, (ready): ReactElement => <SensorsReady ready={ready} />)
		.with(
			{ view: VIEW.ERROR },
			(failed): ReactElement => (
				<Panel title={SENSORS_MESSAGE.MAP_TITLE}>
					<ErrorState error={failed.error} onRetry={failed.retry} />
				</Panel>
			),
		)
		.with(
			{ view: VIEW.LOADING },
			(): ReactElement => (
				<>
					<Skeleton height={TILES_SKELETON_PX} />
					<Skeleton height={MAP_SKELETON_PX} />
				</>
			),
		)
		.exhaustive();
	return (
		<>
			<PageHeader title={SENSORS_MESSAGE.TITLE} subtitle={SENSORS_MESSAGE.SUBTITLE} />
			{body}
		</>
	);
};

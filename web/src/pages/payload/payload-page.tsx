import type { FC, ReactElement } from "react";
import { match } from "ts-pattern";
import { PageHeader } from "../../components/page-header";
import { Panel } from "../../components/panel";
import { ErrorState, Skeleton } from "../../components/states";
import { PAYLOAD_MESSAGE } from "../../messages/payload/message";
import { VIEW } from "../../shared/view";
import { PayloadReady } from "./_components/payload-ready";
import { usePayloadPage } from "./_hooks/use-payload";

const SKELETON_PX = 360;

export const PayloadPage: FC = (): ReactElement => {
	const page = usePayloadPage();
	const body = match(page)
		.with({ view: VIEW.READY }, (ready): ReactElement => <PayloadReady ready={ready} />)
		.with(
			{ view: VIEW.ERROR },
			(failed): ReactElement => (
				<Panel title={PAYLOAD_MESSAGE.HISTOGRAM}>
					<ErrorState error={failed.error} onRetry={failed.retry} />
				</Panel>
			),
		)
		.with({ view: VIEW.LOADING }, (): ReactElement => <Skeleton height={SKELETON_PX} />)
		.exhaustive();
	return (
		<>
			<PageHeader title={PAYLOAD_MESSAGE.TITLE} subtitle={PAYLOAD_MESSAGE.SUBTITLE} />
			{body}
		</>
	);
};

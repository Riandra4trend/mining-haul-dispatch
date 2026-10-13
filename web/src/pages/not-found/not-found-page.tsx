import type { FC, ReactElement } from "react";
import { Link } from "react-router-dom";
import { Panel } from "../../components/panel";
import { EmptyState } from "../../components/states";
import uiStyles from "../../components/ui.module.css";
import { ERROR_MESSAGE } from "../../messages/errors/message";
import { ROUTE } from "../../shared/paths";

export const NotFoundPage: FC = (): ReactElement => (
	<Panel title={ERROR_MESSAGE.NOT_FOUND_TITLE}>
		<EmptyState title={ERROR_MESSAGE.NOT_FOUND_HINT} />
		<Link className={uiStyles.ghostButton} to={ROUTE.LIVE}>
			{ERROR_MESSAGE.BACK_TO_LIVE}
		</Link>
	</Panel>
);

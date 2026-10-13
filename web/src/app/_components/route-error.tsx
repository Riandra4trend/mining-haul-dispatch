import { type FC, type ReactElement, useEffect } from "react";
import { useRouteError } from "react-router-dom";
import uiStyles from "../../components/ui.module.css";
import { LOG_EVENT, logger } from "../../lib/logger";
import { ERROR_MESSAGE } from "../../messages/errors/message";
import styles from "./shell.module.css";

const reload = (): void => window.location.reload();

export const RouteError: FC = (): ReactElement => {
	const error = useRouteError();
	useEffect((): void => {
		logger.error(LOG_EVENT.RENDER_FAILED, { error: error instanceof Error ? error.name : typeof error });
	}, [error]);
	return (
		<main className={styles.fallback}>
			<div className={`${uiStyles.panel} ${uiStyles.state}`} role="alert">
				<p className={uiStyles.stateTitle}>{ERROR_MESSAGE.TITLE}</p>
				<p>{ERROR_MESSAGE.RENDER}</p>
				<button type="button" className={uiStyles.ghostButton} onClick={reload}>
					{ERROR_MESSAGE.RELOAD}
				</button>
			</div>
		</main>
	);
};

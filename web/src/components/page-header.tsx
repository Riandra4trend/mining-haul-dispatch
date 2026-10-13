import type { FC, ReactElement, ReactNode } from "react";
import { APP_MESSAGE } from "../messages/app/message";
import styles from "./page-header.module.css";
import { StatusPill } from "./status-pill";
import { TONE } from "./tone";

type TPageHeaderProps = { title: string; subtitle: string; aside?: ReactNode };

export const PageHeader: FC<TPageHeaderProps> = (props): ReactElement => (
	<div className={styles.pageHeader}>
		<div>
			<h1 className={styles.pageTitle}>{props.title}</h1>
			<p className={styles.pageSubtitle}>{props.subtitle}</p>
		</div>
		<div className={styles.aside}>
			{props.aside}
			<span title={APP_MESSAGE.SYNTHETIC_NOTE}>
				<StatusPill tone={TONE.NEUTRAL} label={APP_MESSAGE.SYNTHETIC} />
			</span>
		</div>
	</div>
);

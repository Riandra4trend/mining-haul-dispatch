import type { FC, ReactElement, ReactNode } from "react";
import styles from "./ui.module.css";

type TPanelProps = {
	title: string;
	actions?: ReactNode;
	flush?: boolean;
	className?: string;
	children: ReactNode;
};

export const Panel: FC<TPanelProps> = (props): ReactElement => {
	const bodyClass = props.flush ? `${styles.panelBody} ${styles.panelFlush}` : styles.panelBody;
	return (
		<section className={`${styles.panel} ${props.className ?? ""}`} aria-label={props.title}>
			<header className={styles.panelHeader}>
				<h2 className={styles.panelTitle}>{props.title}</h2>
				{props.actions}
			</header>
			<div className={bodyClass}>{props.children}</div>
		</section>
	);
};

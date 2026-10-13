import type { FC, ReactElement } from "react";
import type { TTone } from "./tone";
import styles from "./ui.module.css";

type TStatusPillProps = { tone: TTone; label: string; dot?: boolean };

export const StatusPill: FC<TStatusPillProps> = (props): ReactElement => (
	<span className={`${styles.pill} ${styles[props.tone]}`}>
		{props.dot === false ? null : <span className={styles.pillDot} aria-hidden="true" />}
		{props.label}
	</span>
);

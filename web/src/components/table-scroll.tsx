import type { FC, ReactElement, ReactNode } from "react";
import styles from "./ui.module.css";

type TTableScrollProps = { children: ReactNode };

export const TableScroll: FC<TTableScrollProps> = (props): ReactElement => (
	<div className={styles.tableScroll}>{props.children}</div>
);

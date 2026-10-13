import type { CSSProperties, FC, ReactElement } from "react";
import { errorReference, errorText } from "../lib/api-client";
import { ERROR_MESSAGE } from "../messages/errors/message";
import styles from "./ui.module.css";

type TEmptyStateProps = { title: string; hint?: string };

export const EmptyState: FC<TEmptyStateProps> = (props): ReactElement => (
	<div className={styles.state} role="status">
		<p className={styles.stateTitle}>{props.title}</p>
		{props.hint ? <p>{props.hint}</p> : null}
	</div>
);

type TErrorStateProps = { error: unknown; onRetry?: () => void };

export const ErrorState: FC<TErrorStateProps> = (props): ReactElement => {
	const reference = errorReference(props.error);
	return (
		<div className={styles.state} role="alert">
			<p className={styles.stateTitle}>{ERROR_MESSAGE.TITLE}</p>
			<p>{errorText(props.error)}</p>
			{reference ? (
				<p className={styles.reference}>
					{ERROR_MESSAGE.REFERENCE} {reference}
				</p>
			) : null}
			{props.onRetry ? (
				<button type="button" className={styles.ghostButton} onClick={props.onRetry}>
					{ERROR_MESSAGE.RETRY}
				</button>
			) : null}
		</div>
	);
};

type TSkeletonProps = { height: number; width?: string };

export const Skeleton: FC<TSkeletonProps> = (props): ReactElement => {
	const style: CSSProperties = { height: props.height, width: props.width ?? "100%" };
	return <div className={styles.skeleton} style={style} aria-hidden="true" />;
};

import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { linearScale, niceDomain } from "../lib/scales";

type TSparklineProps = { values: readonly number[]; label: string; width?: number; height?: number };

const PADDING = 2;
const MIN_POINTS = 2;
const SEPARATOR = " ";

const linePoints = (values: readonly number[], width: number, height: number): string => {
	const domain = niceDomain([...values], 2, false);
	const x = linearScale({ min: 0, max: values.length - 1 }, { min: PADDING, max: width - PADDING });
	const y = linearScale(domain, { min: height - PADDING, max: PADDING });
	return A.join(
		A.mapWithIndex(values, (index: number, value: number): string => `${x(index)},${y(value)}`),
		SEPARATOR,
	);
};

export const Sparkline: FC<TSparklineProps> = (props): ReactElement => {
	const width = props.width ?? 72;
	const height = props.height ?? 22;
	const enough = props.values.length >= MIN_POINTS;
	return (
		<svg width={width} height={height} role="img" aria-label={props.label}>
			{enough ? (
				<polyline
					points={linePoints(props.values, width, height)}
					fill="none"
					stroke="var(--color-flow)"
					strokeWidth={1.5}
				/>
			) : null}
		</svg>
	);
};

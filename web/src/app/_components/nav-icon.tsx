import type { FC, ReactElement } from "react";
import { match } from "ts-pattern";
import { NAV_ICON, type TNavIcon } from "../_constants/nav";

type TNavIconProps = { icon: TNavIcon };

const SIZE = 18;

export const NavIcon: FC<TNavIconProps> = (props): ReactElement => {
	const path = match(props.icon)
		.with(NAV_ICON.MAP, (): string => "M3 6l5-2 6 2 5-2v14l-5 2-6-2-5 2zM8 4v14M14 6v14")
		.with(NAV_ICON.LIST, (): string => "M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01")
		.with(NAV_ICON.FLOW, (): string => "M4 7h9a4 4 0 010 8H8M4 7l3-3M4 7l3 3M8 15h12")
		.with(
			NAV_ICON.SCALE,
			(): string => "M12 4v16M5 20h14M6 8l-3 6a3 3 0 006 0zM18 8l-3 6a3 3 0 006 0zM6 8h12",
		)
		.with(
			NAV_ICON.SIGNAL,
			(): string =>
				"M12 13v8M9 21h6M8.5 9.5a5 5 0 017 0M5.5 6.5a9.2 9.2 0 0113 0M12 13a1.5 1.5 0 100-3 1.5 1.5 0 000 3z",
		)
		.with(NAV_ICON.CHART, (): string => "M4 20V10M10 20V4M16 20v-7M22 20H2")
		.exhaustive();
	return (
		<svg width={SIZE} height={SIZE} viewBox="0 0 24 24" aria-hidden="true">
			<path
				d={path}
				fill="none"
				stroke="currentColor"
				strokeWidth={1.8}
				strokeLinecap="round"
				strokeLinejoin="round"
			/>
		</svg>
	);
};

import { APP_MESSAGE } from "../../messages/app/message";
import { ROUTE, type TRoute } from "../../shared/paths";

export const NAV_ICON = {
	MAP: "map",
	LIST: "list",
	FLOW: "flow",
	SCALE: "scale",
	SIGNAL: "signal",
	CHART: "chart",
} as const;
export type TNavIcon = (typeof NAV_ICON)[keyof typeof NAV_ICON];

export type TNavItem = { to: TRoute; label: string; icon: TNavIcon };

export const NAV_ITEMS: TNavItem[] = [
	{ to: ROUTE.LIVE, label: APP_MESSAGE.NAV_LIVE, icon: NAV_ICON.MAP },
	{ to: ROUTE.DECISIONS, label: APP_MESSAGE.NAV_DECISIONS, icon: NAV_ICON.LIST },
	{ to: ROUTE.PLAN, label: APP_MESSAGE.NAV_PLAN, icon: NAV_ICON.FLOW },
	{ to: ROUTE.PAYLOAD, label: APP_MESSAGE.NAV_PAYLOAD, icon: NAV_ICON.SCALE },
	{ to: ROUTE.SENSORS, label: APP_MESSAGE.NAV_SENSORS, icon: NAV_ICON.SIGNAL },
	{ to: ROUTE.POLICIES, label: APP_MESSAGE.NAV_POLICIES, icon: NAV_ICON.CHART },
];

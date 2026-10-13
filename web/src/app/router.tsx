import { createBrowserRouter, type RouteObject } from "react-router-dom";
import { DecisionsPage } from "../pages/decisions/decisions-page";
import { LivePage } from "../pages/live/live-page";
import { NotFoundPage } from "../pages/not-found/not-found-page";
import { PayloadPage } from "../pages/payload/payload-page";
import { PlanPage } from "../pages/plan/plan-page";
import { PoliciesPage } from "../pages/policies/policies-page";
import { SensorsPage } from "../pages/sensors/sensors-page";
import { ROUTE } from "../shared/paths";
import { AppShell } from "./_components/app-shell";
import { RouteError } from "./_components/route-error";

const ANY_PATH = "*";

const routes: RouteObject[] = [
	{
		path: ROUTE.LIVE,
		element: <AppShell />,
		errorElement: <RouteError />,
		children: [
			{ index: true, element: <LivePage /> },
			{ path: ROUTE.DECISIONS, element: <DecisionsPage /> },
			{ path: ROUTE.PLAN, element: <PlanPage /> },
			{ path: ROUTE.PAYLOAD, element: <PayloadPage /> },
			{ path: ROUTE.SENSORS, element: <SensorsPage /> },
			{ path: ROUTE.POLICIES, element: <PoliciesPage /> },
			{ path: ANY_PATH, element: <NotFoundPage /> },
		],
	},
];

export const router = createBrowserRouter(routes);

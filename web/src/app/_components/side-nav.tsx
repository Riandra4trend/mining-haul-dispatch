import { A } from "@mobily/ts-belt";
import type { FC, ReactElement } from "react";
import { NavLink, type NavLinkRenderProps } from "react-router-dom";
import { APP_MESSAGE } from "../../messages/app/message";
import { ROUTE } from "../../shared/paths";
import { APP_VERSION } from "../../shared/version";
import { NAV_ITEMS, type TNavItem } from "../_constants/nav";
import { NavIcon } from "./nav-icon";
import styles from "./shell.module.css";

const linkClass = (state: NavLinkRenderProps): string =>
	state.isActive ? `${styles.navLink} ${styles.navActive}` : (styles.navLink ?? "");

export const SideNav: FC = (): ReactElement => (
	<nav className={styles.nav} aria-label={APP_MESSAGE.NAV_LABEL}>
		{A.map(
			NAV_ITEMS,
			(item: TNavItem): ReactElement => (
				<NavLink key={item.to} to={item.to} end={item.to === ROUTE.LIVE} className={linkClass}>
					<NavIcon icon={item.icon} />
					{item.label}
				</NavLink>
			),
		)}
		<div className={styles.navFoot}>
			<span>
				{APP_MESSAGE.PROTOTYPE}
				{APP_MESSAGE.SEPARATOR}
				{APP_MESSAGE.SYNTHETIC}
			</span>
			<span className="num">
				{APP_MESSAGE.VERSION} {APP_VERSION}
			</span>
		</div>
	</nav>
);

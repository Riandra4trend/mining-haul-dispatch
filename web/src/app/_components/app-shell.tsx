import type { FC, ReactElement } from "react";
import { Outlet } from "react-router-dom";
import { LiveProvider } from "../live-context";
import styles from "./shell.module.css";
import { SideNav } from "./side-nav";
import { TopBar } from "./top-bar";

export const AppShell: FC = (): ReactElement => (
	<LiveProvider>
		<div className={styles.shell}>
			<TopBar />
			<SideNav />
			<main className={styles.main}>
				<Outlet />
			</main>
		</div>
	</LiveProvider>
);

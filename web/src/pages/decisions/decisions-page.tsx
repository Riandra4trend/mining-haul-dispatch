import type { FC, ReactElement } from "react";
import { match, P } from "ts-pattern";
import { PageHeader } from "../../components/page-header";
import { Panel } from "../../components/panel";
import { EmptyState, ErrorState, Skeleton } from "../../components/states";
import { DECISIONS_MESSAGE } from "../../messages/decisions/message";
import { DecisionDetail } from "./_components/decision-detail";
import { DecisionFilters } from "./_components/decision-filters";
import { DecisionTable } from "./_components/decision-table";
import styles from "./_components/decisions.module.css";
import { useDecisionsPage } from "./_hooks/use-decisions";

const LIST_SKELETON_PX = 420;

export const DecisionsPage: FC = (): ReactElement => {
	const page = useDecisionsPage();
	const filters = (
		<DecisionFilters
			filters={page.filters}
			trucks={page.trucks}
			list={page.list.data}
			onKind={page.setKind}
			onTruck={page.setTruck}
		/>
	);
	const listBody = match({ data: page.list.data, error: page.list.error })
		.with({ data: { items: [] } }, (): ReactElement => <EmptyState title={DECISIONS_MESSAGE.EMPTY} />)
		.with(
			{ data: P.nonNullable },
			(loaded): ReactElement => (
				<DecisionTable
					items={loaded.data.items}
					selectedId={page.selectedId}
					shiftStartMinute={page.shiftStartMinute}
					onSelect={page.select}
				/>
			),
		)
		.with(
			{ error: P.nonNullable },
			(failed): ReactElement => (
				<ErrorState error={failed.error} onRetry={(): void => void page.list.refetch()} />
			),
		)
		.otherwise((): ReactElement => <Skeleton height={LIST_SKELETON_PX} />);
	return (
		<>
			<PageHeader title={DECISIONS_MESSAGE.TITLE} subtitle={DECISIONS_MESSAGE.SUBTITLE} />
			<div className={styles.layout}>
				<Panel title={DECISIONS_MESSAGE.TITLE} actions={filters} flush>
					{listBody}
				</Panel>
				<DecisionDetail
					query={page.detail}
					shiftStartMinute={page.shiftStartMinute}
					hasSelection={page.selectedId !== null}
				/>
			</div>
		</>
	);
};

import type { CSSProperties, FC, ReactElement } from "react";
import { Panel } from "../../../components/panel";
import { formatNumber } from "../../../lib/format";
import { POLICIES_MESSAGE } from "../../../messages/policies/message";
import { COMPARISON_STATUS } from "../../../shared/domain";
import type { TComparisonView } from "../../../shared/types/reports";
import styles from "./policies.module.css";

type TComparisonProgressProps = { view: TComparisonView };

const OF = " / ";

export const ComparisonProgress: FC<TComparisonProgressProps> = (props): ReactElement => {
	const total = props.view.progress.total;
	const share = total > 0 ? props.view.progress.done / total : 0;
	const fill: CSSProperties = { width: `${share * 100}%` };
	const label =
		props.view.status === COMPARISON_STATUS.RUNNING ? POLICIES_MESSAGE.RUNNING : POLICIES_MESSAGE.PENDING;
	return (
		<Panel title={label}>
			<p className="num">
				{formatNumber(props.view.progress.done)}
				{OF}
				{formatNumber(total)}
			</p>
			<div className={styles.progress}>
				<div className={styles.progressFill} style={fill} />
			</div>
		</Panel>
	);
};

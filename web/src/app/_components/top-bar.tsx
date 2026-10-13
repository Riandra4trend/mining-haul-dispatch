import type { CSSProperties, FC, ReactElement } from "react";
import { match } from "ts-pattern";
import { StatusPill } from "../../components/status-pill";
import { TONE, type TTone } from "../../components/tone";
import { clockTime, shiftProgress } from "../../lib/format";
import { APP_MESSAGE } from "../../messages/app/message";
import { POLICY_SHORT } from "../../messages/domain/message";
import { STREAM_STATUS, type TStreamStatus } from "../../shared/domain";
import { useNetwork } from "../_hooks/use-network";
import { useLive } from "../live-context";
import styles from "./shell.module.css";

type TPillSpec = { tone: TTone; label: string };

const streamPill = (status: TStreamStatus): TPillSpec =>
	match(status)
		.with(STREAM_STATUS.OPEN, (): TPillSpec => ({ tone: TONE.FLOW, label: APP_MESSAGE.STREAM_OPEN }))
		.with(
			STREAM_STATUS.CONNECTING,
			(): TPillSpec => ({ tone: TONE.NEUTRAL, label: APP_MESSAGE.STREAM_CONNECTING }),
		)
		.with(STREAM_STATUS.CLOSED, (): TPillSpec => ({ tone: TONE.WARNING, label: APP_MESSAGE.STREAM_CLOSED }))
		.exhaustive();

export const TopBar: FC = (): ReactElement => {
	const live = useLive();
	const network = useNetwork();
	const pill = streamPill(live.status);
	const state = live.state;
	const timezone = network.data?.shift.timezone ?? "";
	const progress: CSSProperties = {
		width: `${state ? shiftProgress(state.time_min, state.shift_minutes) * 100 : 0}%`,
	};
	return (
		<header className={styles.topbar}>
			<div className={styles.brand}>
				<div className={styles.mark} aria-hidden="true">
					<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true">
						<path d="M2 15h13l3-5h3l1 5v3H2zM6 18a2 2 0 104 0M15 18a2 2 0 104 0" fill="currentColor" />
					</svg>
				</div>
				<div>
					<div className={styles.brandName}>{APP_MESSAGE.PRODUCT}</div>
					<div className={styles.brandSub}>{network.data?.site ?? APP_MESSAGE.SITE_FALLBACK}</div>
				</div>
			</div>
			<div className={styles.topInfo}>
				<span className={styles.hideSmall}>
					<StatusPill
						tone={TONE.NEUTRAL}
						dot={false}
						label={state ? POLICY_SHORT[state.policy] : APP_MESSAGE.LOADING}
					/>
				</span>
				<div className={styles.progress} title={APP_MESSAGE.REPLAY_NOTE}>
					<div className={styles.progressFill} style={progress} />
				</div>
				<div className={styles.clockBlock}>
					<span className={styles.clock}>
						{state ? clockTime(state.shift_start_minute, state.time_min) : APP_MESSAGE.CLOCK_PLACEHOLDER}
					</span>
					<span className={styles.meta}>
						{APP_MESSAGE.SHIFT} {timezone}
					</span>
				</div>
				<StatusPill tone={pill.tone} label={pill.label} />
			</div>
		</header>
	);
};

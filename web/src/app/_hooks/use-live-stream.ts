import { useQuery } from "@tanstack/react-query";
import { useEffect, useRef, useState } from "react";
import { getJson } from "../../lib/api-client";
import { LOG_EVENT, logger } from "../../lib/logger";
import { SOCKET_MESSAGE, STREAM_STATUS, type TStreamStatus } from "../../shared/domain";
import { API_PATH, QUERY_KEY, socketUrl } from "../../shared/paths";
import type { TLiveFrame, TLiveState } from "../../shared/types/live";

const POLL_MS = 4000;
const RECONNECT_BASE_MS = 1000;
const RECONNECT_MAX_MS = 15000;

export type TLiveStream = {
	state: TLiveState | null;
	status: TStreamStatus;
	error: unknown;
	retry: () => void;
};

const parseFrame = (data: unknown): TLiveFrame | null => {
	try {
		const frame = JSON.parse(String(data)) as TLiveFrame;
		return frame.type === SOCKET_MESSAGE.FRAME ? frame : null;
	} catch {
		logger.warn(LOG_EVENT.SOCKET_BAD_FRAME);
		return null;
	}
};

export const useLiveStream = (): TLiveStream => {
	const [frame, setFrame] = useState<TLiveState | null>(null);
	const [status, setStatus] = useState<TStreamStatus>(STREAM_STATUS.CONNECTING);
	const attempts = useRef(0);
	const polled = useQuery({
		queryKey: [QUERY_KEY.LIVE],
		queryFn: (): Promise<TLiveState> => getJson<TLiveState>(API_PATH.LIVE_STATE),
		refetchInterval: status === STREAM_STATUS.OPEN ? false : POLL_MS,
	});

	useEffect((): (() => void) => {
		let socket: WebSocket | null = null;
		let timer: number | undefined;
		let stopped = false;
		const connect = (): void => {
			socket = new WebSocket(socketUrl(window.location));
			socket.onopen = (): void => {
				attempts.current = 0;
				setStatus(STREAM_STATUS.OPEN);
			};
			socket.onmessage = (event: MessageEvent): void => {
				const parsed = parseFrame(event.data);
				if (parsed) {
					setFrame(parsed);
				}
			};
			socket.onclose = (): void => {
				if (stopped) {
					return;
				}
				setStatus(STREAM_STATUS.CLOSED);
				logger.info(LOG_EVENT.SOCKET_CLOSED, { attempt: attempts.current });
				const delay = Math.min(RECONNECT_MAX_MS, RECONNECT_BASE_MS * 2 ** attempts.current);
				attempts.current += 1;
				timer = window.setTimeout(connect, delay);
			};
		};
		connect();
		return (): void => {
			stopped = true;
			window.clearTimeout(timer);
			socket?.close();
		};
	}, []);

	return {
		state: frame ?? polled.data ?? null,
		status,
		error: frame ? null : polled.error,
		retry: (): void => {
			void polled.refetch();
		},
	};
};

import { createContext, type FC, type ReactElement, type ReactNode, useContext } from "react";
import { STREAM_STATUS } from "../shared/domain";
import { type TLiveStream, useLiveStream } from "./_hooks/use-live-stream";

const EMPTY_STREAM: TLiveStream = {
	state: null,
	status: STREAM_STATUS.CONNECTING,
	error: null,
	retry: (): void => undefined,
};

const LiveContext = createContext<TLiveStream>(EMPTY_STREAM);

type TLiveProviderProps = { children: ReactNode };

export const LiveProvider: FC<TLiveProviderProps> = (props): ReactElement => {
	const stream = useLiveStream();
	return <LiveContext.Provider value={stream}>{props.children}</LiveContext.Provider>;
};

export const useLive = (): TLiveStream => useContext(LiveContext);

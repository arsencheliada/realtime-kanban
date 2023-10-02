import { useEffect } from "react";
import { WS_URL, api, type BoardEvent } from "./api";
import { useBoard } from "./store";

const RECONNECT_DELAY_MS = 2000;

export const useBoardSocket = () => {
  useEffect(() => {
    let socket: WebSocket | null = null;
    let reconnectTimer: number | undefined;
    let isClosed = false;
    const { setCards, applyEvent, setStatus } = useBoard.getState();

    const connect = () => {
      setStatus("connecting");
      socket = new WebSocket(WS_URL);
      socket.onopen = async () => {
        setStatus("online");
        setCards(await api.list()); // resync after (re)connect so no event is missed
      };
      socket.onmessage = (message) => applyEvent(JSON.parse(message.data) as BoardEvent);
      socket.onclose = () => {
        setStatus("offline");
        if (!isClosed) reconnectTimer = window.setTimeout(connect, RECONNECT_DELAY_MS);
      };
    };

    connect();
    return () => {
      isClosed = true;
      window.clearTimeout(reconnectTimer);
      socket?.close();
    };
  }, []);
};

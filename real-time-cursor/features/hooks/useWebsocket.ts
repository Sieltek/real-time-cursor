"use client";
import { useEffect, useRef, useCallback, useState } from "react";
import { User } from "../types";

export function useWebsocket() {
  const websocketRef = useRef<WebSocket | null>(null);
  const [lastMessage, setLastMessage] = useState<User[] | null>(null);

  const sendMessage = useCallback((message: string) => {
    const ws = websocketRef.current;

    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(message);
    }
  }, []);

  useEffect(() => {
    const ws = new WebSocket("ws://localhost:8000/ws");
    websocketRef.current = ws;

    const handleOpen = () => {
      ws.send(
        JSON.stringify({
          type: "cursor_position",
          username: "testazer",
          state: null,
        }),
      );
    };

    const handleMessage = (event: MessageEvent) => {
      const lastMessage = JSON.parse(event.data);
      setLastMessage(lastMessage);
    };

    ws.addEventListener("open", handleOpen);
    ws.addEventListener("message", handleMessage);

    return () => {
      ws.removeEventListener("open", handleOpen);
      ws.removeEventListener("message", handleMessage);
      ws.close();
    };
  }, []);

  return { websocket: websocketRef.current, sendMessage, lastMessage };
}

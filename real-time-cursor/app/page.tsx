"use client";
import { useWebsocket } from "@/features/hooks/useWebsocket";
import { useEffect, useMemo } from "react";
import { throttle } from "lodash";
import { User } from "@/features/types";
import { Cursor } from "@/features/components/Cursor";

const renderCursor = (users: User[]) => {
  return users.map((u) => {
    return (
      <Cursor
        key={u.uuid}
        point={[u.state.x, u.state.y]}
      />
    );
  });
};

export default function Home() {
  const { websocket, sendMessage, lastMessage } = useWebsocket();
  const THROTTLE = 50;

  const throttledSend = useMemo(
    () => throttle(sendMessage, THROTTLE),
    [sendMessage],
  );

  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      throttledSend(
        JSON.stringify({
          type: "cursor_position",
          username: "testazer",
          state: {
            x: e.clientX,
            y: e.clientY,
          },
        }),
      );
    };

    window.addEventListener("mousemove", handleMouseMove);

    return () => {
      window.removeEventListener("mousemove", handleMouseMove);
      throttledSend.cancel();
    };
  }, [sendMessage, throttledSend, websocket]);
  if (lastMessage) return renderCursor(lastMessage);
  return null;
}

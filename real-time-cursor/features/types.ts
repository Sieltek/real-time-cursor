import { UUID } from "crypto";

export type User = {
  username: string;
  uuid: UUID;
  state: {
    x: number;
    y: number;
  };
};

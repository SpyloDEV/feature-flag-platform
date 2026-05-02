export type FlagStatus = "active" | "inactive" | "archived";

export type FlagType = "boolean" | "string" | "number" | "json";

export type FeatureFlag = {
  id: string;
  key: string;
  name: string;
  description: string;
  status: FlagStatus;
  flagType: FlagType;
  defaultValue: unknown;
};

export type Segment = {
  id: string;
  key: string;
  name: string;
  description: string;
  matches: number;
};

import React from "react";
import { Composition } from "remotion";
import { ShortTemplate, type ShortProps } from "./ShortTemplate";
import { MyComposition } from "./Composition";

const defaults: ShortProps = { voice: "", words: [], scenes: [], durationSec: 20 };

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <MyComposition />
      <Composition
        id="ShortTemplate"
        component={ShortTemplate}
        width={1080}
        height={1920}
        fps={30}
        durationInFrames={600}
        defaultProps={defaults}
        calculateMetadata={({ props }) => ({ durationInFrames: Math.max(30, Math.round(props.durationSec * 30)) })}
      />
    </>
  );
};

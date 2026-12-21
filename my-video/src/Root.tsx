import { Composition, type CalculateMetadataFunction } from "remotion";
import { Short } from "./short/Short";
import { defaultProps, type ShortProps } from "./short/types";
import { durationSecToFrames } from "./short/util";

const FPS = 30;

const calculateMetadata: CalculateMetadataFunction<ShortProps> = ({ props }) => ({
  durationInFrames: durationSecToFrames(props.durationSec, FPS),
});

export const RemotionRoot: React.FC = () => (
  <Composition
    id="DrByteShort"
    component={Short}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={durationSecToFrames(defaultProps.durationSec, FPS)}
    defaultProps={defaultProps}
    calculateMetadata={calculateMetadata}
  />
);

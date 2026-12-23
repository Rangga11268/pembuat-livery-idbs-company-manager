import React from "react";
import { Composition } from "remotion";
import { SpotlightA7X } from "./SpotlightA7X";
import { LineupMalam7xGank } from "./LineupMalam7xGank";
import { SpotlightCineticV4 } from "./SpotlightCineticV4";
import { DearGodLyricFilm } from "./DearGodLyricFilm";
import { DearGodSkyLyric } from "./DearGodSkyLyric";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="SpotlightA7X"
        component={SpotlightA7X}
        durationInFrames={540}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="LineupMalam7xGank"
        component={LineupMalam7xGank}
        durationInFrames={630}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="SpotlightCineticV4"
        component={SpotlightCineticV4}
        durationInFrames={960}
        fps={60}
        width={1080}
        height={1920}
      />
      <Composition
        id="DearGodLyricFilm"
        component={DearGodLyricFilm}
        durationInFrames={1200}
        fps={60}
        width={1080}
        height={1920}
      />
      <Composition
        id="DearGodSkyLyric"
        component={DearGodSkyLyric}
        durationInFrames={1200}
        fps={60}
        width={1080}
        height={1920}
      />
    </>
  );
};

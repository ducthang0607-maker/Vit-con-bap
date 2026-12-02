import React from "react";
import { Composition } from "remotion";
import { Song } from "./Song";
import data from "./song.json";

export const Root: React.FC = () => (
  <>
    <Composition id="Song" component={Song} durationInFrames={Math.ceil((data as any).total * 30)}
      fps={30} width={1920} height={1080} />
    <Composition id="SongV" component={Song} durationInFrames={Math.ceil((data as any).total * 30)}
      fps={30} width={1080} height={1920} />
  </>
);

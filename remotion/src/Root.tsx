import React from "react";
import { Composition } from "remotion";
import { Song } from "./Song";
import { makeSkit, SkitData } from "./Skit";
import data from "./song.json";
import s1 from "./skits/do-be-con-gi.json";
import s2 from "./skits/heo-con-tham-an.json";
import s3 from "./skits/ech-hat-xi.json";

const skits: SkitData[] = [s1 as any, s2 as any, s3 as any];

export const Root: React.FC = () => (
  <>
    <Composition id="Song" component={Song} durationInFrames={Math.ceil((data as any).total * 30)} fps={30} width={1920} height={1080} />
    <Composition id="SongV" component={Song} durationInFrames={Math.ceil((data as any).total * 30)} fps={30} width={1080} height={1920} />
    {skits.map((s) => (
      <Composition key={s.id} id={`Skit-${s.id}`} component={makeSkit(s)} durationInFrames={Math.ceil(s.total * 30)} fps={30} width={1080} height={1920} />
    ))}
  </>
);

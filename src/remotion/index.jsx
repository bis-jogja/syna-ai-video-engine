import React from "react";
import {Composition, OffthreadVideo, staticFile, useCurrentFrame, interpolate, registerRoot} from "remotion";
const SynaFinal=()=> {
 const f=useCurrentFrame();
 const intro=interpolate(f,[0,18,45,65],[0,1,1,0],{extrapolateRight:"clamp"});
 const outro=interpolate(f,[315,340,359],[0,1,1],{extrapolateLeft:"clamp"});
 return <div style={{flex:1,background:"#030916",position:"relative",fontFamily:"Arial,sans-serif"}}>
  <OffthreadVideo src={staticFile("hyperframes.mp4")} muted style={{width:"100%",height:"100%",objectFit:"cover"}}/>
  <div style={{position:"absolute",inset:0,background:"linear-gradient(90deg,#02071388,transparent 75%)",opacity:intro}}/>
  <div style={{position:"absolute",left:64,top:54,color:"#52e5ff",fontSize:20,letterSpacing:8,opacity:intro}}>SYNA ORIGINAL • YOGYAKARTA</div>
  <div style={{position:"absolute",right:64,bottom:54,textAlign:"right",color:"#ffc16a",fontSize:17,letterSpacing:4,opacity:outro}}>BUILT WITH OPEN TOOLS<br/>SYNA AI STUDIO</div>
 </div>
};
const Root=()=> <Composition id="SynaFinal" component={SynaFinal} durationInFrames={360} fps={24} width={1280} height={720}/>;
registerRoot(Root);

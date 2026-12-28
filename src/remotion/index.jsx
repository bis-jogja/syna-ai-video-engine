import React from "react";
import {Composition, OffthreadVideo, staticFile, useCurrentFrame, interpolate, registerRoot} from "remotion";

const SynaFinal=()=> {
 const f=useCurrentFrame();
 const intro=interpolate(f,[0,18,45,65],[0,1,1,0],{extrapolateRight:"clamp"});
 const outro=interpolate(f,[315,340,359],[0,1,1],{extrapolateLeft:"clamp"});
 return <div style={{flex:1,background:"#030916",position:"relative",fontFamily:"Arial,sans-serif",overflow:"hidden"}}>
  <OffthreadVideo src={staticFile("hyperframes.mp4")} muted style={{width:"100%",height:"100%",objectFit:"cover"}}/>
  <div style={{position:"absolute",inset:0,background:"linear-gradient(90deg,#02071388,transparent 75%)",opacity:intro}}/>
  <div style={{position:"absolute",left:112,top:76,color:"#52e5ff",fontSize:28,letterSpacing:9,opacity:intro}}>SYNA ORIGINAL • YOGYAKARTA</div>
  <div style={{position:"absolute",right:112,bottom:88,textAlign:"right",color:"#ffc16a",fontSize:22,letterSpacing:5,opacity:outro}}>BUILT WITH OPEN TOOLS<br/>SYNA AI STUDIO</div>
 </div>
};
const Root=()=> <Composition id="SynaFinal" component={SynaFinal} durationInFrames={360} fps={24} width={1920} height={1080}/>;
registerRoot(Root);

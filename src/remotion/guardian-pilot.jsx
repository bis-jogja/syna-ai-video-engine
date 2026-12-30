import React from "react";
import {Composition, registerRoot, useCurrentFrame, interpolate, Easing} from "remotion";

const W=1080,H=1920;
const clamp={extrapolateLeft:"clamp",extrapolateRight:"clamp"};
const ease=Easing.bezier(.18,.72,.2,1);
const Scene=()=>{
 const f=useCurrentFrame(),t=f/24;
 const shake=t>11&&t<16?Math.sin(f*2.1)*Math.min(10,(t-11)*2):0;
 const gateOpen=interpolate(t,[11,15,18],[0,0,1],clamp);
 const eye=interpolate(t,[13.2,14.4,15.5],[0,.95,1],clamp);
 const glow=interpolate(t,[0,3,10,12,16,20],[.25,.35,.2,.7,.95,.2],clamp);
 const title= t<3?"JANGAN SENTUH":t<6?"GERBANG ITU!":t<11?"SIMBOLNYA MENYALA":t<16?"ADA SESUATU...":"TERNYATA ADA PENUNGGUNYA";
 const sub=t<3?"SEBUAH PERINGATAN TERLAMBAT":t<6?"DAN DIA BARU SAJA BANGUN":t<11?"SEGEL KUNO MULAI RETAK":t<16?"SATU MATA TERBUKA":""CUMA PINTU, KATANYA..."";
 const fade=interpolate(t,[0,.5,19,20],[0,1,1,0],clamp);
 const brand=interpolate(t,[17.8,18.5,20],[0,1,1],clamp);
 return <div style={{width:W,height:H,overflow:"hidden",position:"relative",background:"radial-gradient(ellipse at 50% 42%,#172b50 0%,#071020 48%,#02050d 100%)",fontFamily:"Arial,sans-serif",color:"#f2f7ff"}}>
 <svg width={W} height={H} viewBox="0 0 1080 1920" style={{position:"absolute",inset:0}}>
 <defs>
  <linearGradient id="sky" x2="0" y2="1"><stop stopColor="#172e52"/><stop offset=".55" stopColor="#080f20"/><stop offset="1" stopColor="#02050b"/></linearGradient>
  <linearGradient id="stone" x2="1" y2="1"><stop stopColor="#66758a"/><stop offset=".3" stopColor="#26374e"/><stop offset=".7" stopColor="#101a2b"/><stop offset="1" stopColor="#718096"/></linearGradient>
  <linearGradient id="gold" x2="0" y2="1"><stop stopColor="#fff0ad"/><stop offset=".5" stopColor="#d69b4b"/><stop offset="1" stopColor="#68401f"/></linearGradient>
  <radialGradient id="aura"><stop stopColor="#58d9ff" stopOpacity=".9"/><stop offset="1" stopColor="#1678ff" stopOpacity="0"/></radialGradient>
  <filter id="blur"><feGaussianBlur stdDeviation="28"/></filter>
  <filter id="glow"><feGaussianBlur stdDeviation="12"/></filter>
 </defs>
 <rect width="1080" height="1920" fill="url(#sky)"/>
 {Array.from({length:70},(_,i)=><circle key={i} cx={(i*173)%1080} cy={(i*293)%900} r={(i%3)+1} fill="#b9d9ff" opacity={.15+(i%4)*.1}/>)}
 <circle cx="820" cy="270" r="118" fill="#b7d7f6" opacity=".12"/>
 <circle cx="820" cy="270" r="78" fill="#d6e8ff" opacity=".13"/>
 <path d="M0 1100 L150 780 270 1030 410 700 560 1050 720 780 900 1060 1080 760 1080 1450 0 1450Z" fill="#0b1729"/>
 <path d="M0 1300 L180 1060 330 1250 510 990 710 1280 890 1040 1080 1260 1080 1600 0 1600Z" fill="#101d30"/>
 <ellipse cx="540" cy="1450" rx="540" ry="180" fill="#3ba9ff" opacity={glow*.18} filter="url(#blur)"/>
 <g transform={`translate(${shake},0)`}>
  <path d="M160 1410V600Q160 480 280 480H800Q920 480 920 600V1410Z" fill="#050a13" stroke="#74859a" strokeWidth="20"/>
  <path d="M220 1370V620Q220 540 300 540H780Q860 540 860 620V1370Z" fill="url(#stone)" stroke="#a0afbf" strokeOpacity=".55" strokeWidth="8"/>
  <path d="M290 1370V700Q290 620 370 620H710Q790 620 790 700V1370Z" fill="#030812" stroke="#d0a66b" strokeWidth="9"/>
  <path d="M350 1370V740Q350 680 410 680H670Q730 680 730 740V1370Z" fill="#081323"/>
  <path d="M540 670V1370" stroke="#d3a65f" strokeWidth="8" opacity=".7"/>
  <path d="M330 810L540 730 750 810M330 1020L540 940 750 1020M330 1230L540 1150 750 1230" fill="none" stroke="#6b7c92" strokeWidth="8" opacity=".7"/>
  <path d="M500 900L540 840 580 900 540 970Z" fill="#4ddcff" opacity={glow} filter="url(#glow)"/>
  <path d="M540 860L565 910 540 960 515 910Z" fill="none" stroke="#9af1ff" strokeWidth="8" opacity={glow}/>
  <path d="M160 600H920L870 510H210Z" fill="url(#stone)" stroke="#a9b9ca" strokeWidth="12"/>
  <path d="M125 500H955L900 430H180Z" fill="#263950" stroke="#8194aa" strokeWidth="10"/>
  <path d="M220 550V1370M860 550V1370" stroke="#d3a66a" strokeWidth="10" opacity=".6"/>
  {Array.from({length:8},(_,i)=><path key={i} d={`M${300+i*68} 540v-60`} stroke="#d3a66a" strokeWidth="5" opacity=".55"/>)}
  <path d="M350 1370L350 720Q350 680 410 680H670Q730 680 730 720L730 1370" fill="none" stroke="#d5a65c" strokeWidth="8" opacity=".8"/>
  <g opacity={eye}>
   <ellipse cx="540" cy="1080" rx="170" ry="90" fill="#42bfff" opacity=".55" filter="url(#glow)"/>
   <path d="M385 1080Q540 940 695 1080Q540 1220 385 1080Z" fill="#07111e" stroke="#8feaff" strokeWidth="9"/>
   <ellipse cx="540" cy="1080" rx="48" ry="68" fill="#b8f5ff"/>
   <ellipse cx="540" cy="1080" rx="18" ry="56" fill="#07101b"/>
   <circle cx="558" cy="1054" r="12" fill="white"/>
  </g>
  <g transform={`translate(0,${gateOpen*100})`} opacity={1-gateOpen*.55}>
   <path d="M350 700H535V1370H350Z" fill="#15243a" stroke="#7d8ea3" strokeWidth="7"/>
   <path d="M545 700H730V1370H545Z" fill="#15243a" stroke="#7d8ea3" strokeWidth="7"/>
  </g>
 </g>
 <path d="M0 1570L220 1460 390 1580 540 1480 710 1580 900 1460 1080 1550V1920H0Z" fill="#050b15"/>
 <g transform="translate(540 1510)">
  <ellipse cx="0" cy="0" rx="65" ry="20" fill="#55cfff" opacity=".45" filter="url(#glow)"/>
  <path d="M-28 0L-22 -125Q0 -150 22 -125L28 0 75 110H-75Z" fill="#080d18" stroke="#4b607a" strokeWidth="5"/>
  <path d="M-25 -125L-42 -80 -18 -60 0 -100 18 -60 42 -80 25 -125" fill="#172941"/>
  <path d="M-18 -115L0 -130 18 -115" fill="none" stroke="#e2b36b" strokeWidth="5"/>
  <path d="M-18 -120L-8 -112 8 -112 18 -120" fill="#d8f6ff" opacity=".8"/>
 </g>
 <g opacity={glow}>
  {Array.from({length:18},(_,i)=><path key={i} d={`M${(i*79)%1080} ${950+(i*137)%560} l${(i%2?1:-1)*20} -${25+(i%4)*12}`} stroke="#62dfff" strokeWidth="4" opacity=".8"/>)}
 </g>
 </svg>
 <div style={{position:"absolute",inset:0,background:"linear-gradient(180deg,#02071366 0%,transparent 28%,transparent 68%,#02050de8 100%)"}}/>
 <div style={{position:"absolute",top:82,left:72,right:72,display:"flex",justifyContent:"space-between",alignItems:"center",opacity:fade}}>
  <div style={{fontSize:24,letterSpacing:7,color:"#76e8ff",fontWeight:800}}>SYNA ORIGINAL</div>
  <div style={{fontSize:18,letterSpacing:4,color:"#d9b578"}}>FANTASY / 001</div>
 </div>
 <div style={{position:"absolute",left:72,right:72,bottom:240,textAlign:"center",opacity:fade}}>
  <div style={{fontSize:22,letterSpacing:8,color:"#70e5ff",fontWeight:700,marginBottom:22}}> {t<3?"PERINGATAN":t<11?"SEGEL KUNO":t<16?"DIA TERBANGUN":"PLOT TWIST"} </div>
  <div style={{fontSize:58,fontWeight:900,letterSpacing:1,lineHeight:1.05,textShadow:"0 8px 35px #000"}}>{title}</div>
  <div style={{fontSize:25,letterSpacing:4,color:"#c5d8e9",marginTop:22}}>{sub}</div>
 </div>
 <div style={{position:"absolute",bottom:92,left:72,right:72,display:"flex",justifyContent:"space-between",alignItems:"center",opacity:brand}}>
  <div style={{fontSize:32,fontWeight:900,letterSpacing:10,color:"#f2c57b"}}>SYNA</div>
  <div style={{fontSize:19,letterSpacing:3,color:"#c4d8ed"}}>LANJUT PART 2?</div>
 </div>
 <div style={{position:"absolute",left:0,right:0,top:0,height:5,background:"#ffffff22"}}>
  <div style={{height:5,width:`${f/479*100}%`,background:"#64dfff"}}/>
 </div>
 </div>;
};
const Root=()=> <Composition id="GuardianGatePilot" component={Scene} durationInFrames={480} fps={24} width={W} height={H}/>;
registerRoot(Root);

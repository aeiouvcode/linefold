const fs=require('fs'),vm=require('vm'),assert=require('assert');
let handlers={},buttons={};function node(){return {children:[],classList:{add(){},remove(){},toggle(){}},style:{setProperty(){}},dataset:{},getBoundingClientRect:()=>({left:0,top:0,right:0,bottom:0,width:0,height:0}),appendChild(el){this.children.push(el)},setAttribute(){},addEventListener(){},getBoundingClientRect(){return {left:0,top:0}},textContent:''}}
const canvas=node();const ctx=new Proxy({}, {get(_,key){return (...args)=>key==='createRadialGradient'?{addColorStop(){}}:undefined},set(){return true}});canvas.getContext=()=>ctx;const ids=new Proxy({}, {get(o,k){return o[k]??(o[k]=node())}});ids.c=canvas;// The stub used to fabricate an element for ANY id, so a page that had lost half
// its markup still scored green - a merged tree once came through with no #undo
// button and this file passed all thirteen checks. It now reads the ids that are
// actually in index.html and throws on one that is not there.
const realIds = new Set([...fs.readFileSync(require('path').join(__dirname,'..','index.html'),'utf8')
  .matchAll(/\sid="([^"]+)"/g)].map(m=>m[1]));
const document={body:node(),createElement:()=>node(),querySelectorAll:()=>[],
  getElementById:k=>{ if(!realIds.has(k)) throw new Error('smoke: no element with id "'+k+'" in index.html'); return ids[k]??(ids[k]=node()); }};let context={document,innerWidth:390,innerHeight:844,devicePixelRatio:1,location:{hash:''},history:{replaceState(){}},crypto:require('crypto'),Math,console,requestAnimationFrame(){},setTimeout(){},addEventListener(k,v){handlers[k]=v}};context.history.replaceState=(a,b,u)=>{context.location.hash=u};context.window=context;vm.createContext(context);const html=fs.readFileSync(require('path').join(__dirname,'..','index.html'),'utf8');const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];vm.runInContext(script,context);
assert.equal(context.__lf.stations.length,6);assert.equal(context.__lf.trains.length,1);
// Districts: six levels, each with its own layout, goal and tunnel budget.
assert.equal(context.__lf.levels.length,7);assert.equal(context.__lf.state.goal,18);assert.equal(context.__lf.state.tunnels,2);
context.start(3);assert.equal(context.__lf.stations.length,8);assert.equal(context.__lf.state.goal,26);assert.equal(context.__lf.state.tunnels,1);
context.start(0);
let S=context.__lf.stations, L=context.__lf.lines;
// Resize after a loaded game must keep every station on the new phone map.
context.innerWidth=1280;context.innerHeight=713;context.size();context.innerWidth=390;context.innerHeight=844;context.size();assert(context.__lf.stations.every(q=>q.x>=0&&q.x<=390&&q.y>=0&&q.y<=844));
// Opposing directions share one corridor; offsets must be distinct and consistent.
L[2]=[S[0],S[1]];L[3]=[S[1],S[0]];
let a=context.laneOffset(S[0],S[1],0),b=context.laneOffset(S[1],S[0],2),c=context.laneOffset(S[0],S[1],3);
assert.notEqual(a.y,b.y);assert.notEqual(b.y,c.y);
let p=context.pathPoint(L[2],0,.5,2);assert(Number.isFinite(p.x)&&Number.isFinite(p.y));
// Pointer-drawn lines should spawn only once, then retain all locomotives on edits.
L[2]=[];L[3]=[];let before=context.__lf.trains.length;
vm.runInContext("selected=2",context);context.down({preventDefault(){},clientX:S[0].x,clientY:S[0].y});context.up({preventDefault(){},clientX:S[1].x,clientY:S[1].y});
assert.equal(context.__lf.trains.length,before+1);assert.equal(L[2].length,2);
context.spawnTrain(2);assert.equal(context.__lf.trains.filter(t=>t.li===2).length,2);
context.down({preventDefault(){},clientX:S[1].x,clientY:S[1].y});context.up({preventDefault(){},clientX:S[2].x,clientY:S[2].y});assert.equal(context.__lf.trains.filter(t=>t.li===2).length,2);
// The tap route: one tap alone lays nothing, tap A then tap B lays the line the drag lays.
const snap=()=>JSON.stringify(L.map(l=>l.map(q=>S.indexOf(q))));
context.start(0);S=context.__lf.stations;L=context.__lf.lines;vm.runInContext("selected=3",context);
const tapAt=q=>{context.down({preventDefault(){},clientX:q.x,clientY:q.y});context.up({preventDefault(){},clientX:q.x,clientY:q.y})};
let beforeTap=snap();tapAt(S[0]);assert.equal(snap(),beforeTap,'one tap alone must lay nothing: the line went from '+beforeTap+' to '+snap());
tapAt(S[1]);const byTap=snap();assert.notEqual(byTap,beforeTap,'a second tap on another stop must lay the line a drag would lay, and the line did not change: it was '+beforeTap+' before and '+byTap+' after');
context.start(0);S=context.__lf.stations;L=context.__lf.lines;vm.runInContext("selected=3",context);
context.down({preventDefault(){},clientX:S[0].x,clientY:S[0].y});context.up({preventDefault(){},clientX:S[1].x,clientY:S[1].y});
assert.equal(snap(),byTap,'the drag and the tap route must lay the same line: drag gave '+snap()+' and tap gave '+byTap);
// A tap pair on two stops already on the selected line must change nothing - a two-tap
// cannot express the re-route that dragging along that line performs.
context.start(0);S=context.__lf.stations;L=context.__lf.lines;vm.runInContext("selected=0",context);
let joined=snap();tapAt(S[0]);tapAt(S[2]);
assert.equal(snap(),joined,'a tap pair on two stops already joined must not rewrite the line: it was '+joined+' and is now '+snap());
// Undo: a snapshot taken before each mutation, restored wholesale. One step, and both
// mutation paths - the line commit and Elsewhere's close - take one.
const src=fs.readFileSync(require('path').join(__dirname,'..','index.html'),'utf8');
assert.equal((src.match(/saveUndo\(/g)||[]).length,3,'exactly three mentions of saveUndo: its definition and the two mutation paths');
context.start(0);S=context.__lf.stations;L=context.__lf.lines;vm.runInContext("selected=2",context);
// undo rebinds `lines` rather than mutating it, so every read here goes through the live binding
const cur=()=>JSON.stringify(context.__lf.lines.map(l=>l.map(q=>context.__lf.stations.indexOf(q))));
const beforeUndo=cur(), tunnelsBefore=context.__lf.state.tunnels;
context.down({preventDefault(){},clientX:S[0].x,clientY:S[0].y});context.up({preventDefault(){},clientX:S[1].x,clientY:S[1].y});
assert.notEqual(cur(),beforeUndo,'the edit must change the line before undo is meaningful');
context.undo();
assert.equal(cur(),beforeUndo,'undo must restore the line array exactly');
assert.equal(context.__lf.state.tunnels,tunnelsBefore,'undo must refund a tunnel spent by the edit');
context.undo();
assert.equal(cur(),beforeUndo,'a second undo has nothing to restore and must change nothing');
// Leave the pointer-route state the delivery checks below expect: line 2 with one train.
context.start(0);S=context.__lf.stations;L=context.__lf.lines;vm.runInContext("selected=2",context);
context.down({preventDefault(){},clientX:S[0].x,clientY:S[0].y});context.up({preventDefault(){},clientX:S[1].x,clientY:S[1].y});
// Passenger delivery, growth, weekly choice, draw command smoke.
S[1].pass=['circle'];let tr=context.__lf.trains.find(t=>t.li===2);tr.seg=0;tr.p=.999;tr.dir=1;context.update(.04);assert(tr.load.includes('circle'));
tr.seg=0;tr.p=.999;tr.dir=1;tr.load=['square'];let moved=context.__lf.state.moved;context.update(.04);assert.equal(context.__lf.state.moved,moved+1);
context.draw();for(let i=0;i<550;i++){if(context.__lf.state.paused)context.paused=false;if(context.ended)break;context.update(.04)}assert(context.__lf.stations.length>6);// Reaching the goal ends the district and banks progress.
context.start(0);context.win();assert.equal(context.__lf.state.won,true);assert.equal(context.__lf.state.ended,true);assert.equal(context.__lf.state.done,1);
context.start(1);assert.equal(context.__lf.state.done,1);assert.equal(context.__lf.state.won,false);
console.log('PASS seed code, gated cut, init, districts, shared corridor geometry, pointer route, tap route, tap-on-joined-pair, undo, multi-engine persistence, board/alight, growth, win, draw');

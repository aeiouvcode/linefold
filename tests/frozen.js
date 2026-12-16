// Run the real loop for 60 frames (t reaches 1.000 s, so every station has finished
// its birth pop and the train has moved a known distance), then hold the timestamp
// constant: dt becomes 0, the game freezes, and draw keeps painting the same state.
(function(){var n=0,step=1000/60;
window.requestAnimationFrame=function(cb){return setTimeout(function(){n++;cb(n<60?n*step:60*step)},0)};
var s=12345;Math.random=function(){s=(s*1664525+1013904223)>>>0;return s/4294967296};window.__reset=function(){s=12345}})();

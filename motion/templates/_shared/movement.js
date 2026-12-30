(() => {
  const clamp=x=>Math.min(1,Math.max(0,x));
  const glide=x=>x*x*(3-2*x);
  function curve(profile,time){
    const t=clamp(time);
    if(!t||t===1)return t;
    switch(profile){
      case 'spring':return 1-Math.exp(-7*t)*Math.cos(10*t)*(1-t);
      case 'snap':return 1-(1-t)**5;
      case 'coast':return glide(t);
      case 'damped':return 1-(1+6*t)*Math.exp(-7*t)*(1-t);
      case 'float':return (1-Math.cos(Math.PI*t))/2;
      case 'settle':return 1-(1-t)**3*Math.cos(5*t);
      default:return 1-(1-t)**3;
    }
  }
  window.ODMotion=Object.freeze({curve,stagger:(t,i,gap=.08)=>clamp(t-i*gap),
    parallax:(distance,depth)=>distance*clamp(depth),follow:(t,lag)=>glide(clamp(t-lag))});
})();
